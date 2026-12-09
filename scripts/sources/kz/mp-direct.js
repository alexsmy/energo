#!/usr/bin/env node
/* Прямой паратор MP.kz — крупнейшей частной B2B-площадки Казахстана.
 * Серверный HTML списка: /tenders/?keyword=<запрос>&page=<N>&sort=2
 * Внутри Vue-компоненты tender-row/tender-lot-row с JSON и БИН заказчика. */
'use strict';

const { ThrottledClient } = require('../../lib/throttle.js');
const { makeRecord, matchEnterprise, TM } = require('./common.js');

const NAME = 'mp-direct';
const BASE = 'https://mp.kz/tenders/';

function clean(s) {
  return String(s || '').replace(/\s+/g, ' ').trim();
}

function first(re, block) {
  const m = re.exec(block);
  return m ? clean(m[1]) : '';
}

/* Блок = одна закупка (многолотовая tenders-row или одиночная lot-row). */
function parseBlock(block) {
  const lotHref = /href="(\/tender\/\d+[^"]*)"/.exec(block);
  const lotId = /\/tender\/(\d+)/.exec(block);
  const tenderId = /\/tenders\/t(\d+)/.exec(block);
  return {
    id: 'MP:' + (lotId ? lotId[1] : ''),
    regNumber: tenderId ? 'MP-T:' + tenderId[1] : ('MP:' + (lotId ? lotId[1] : '')),
    title: first(/class="list-lot__link"[^>]*>([\s\S]*?)<\/a>/, block),
    customer: first(/class="list-lot__company"[^>]*>([\s\S]*?)<\/a>/, block),
    customerInn: first(/"identity":"(\d+)"/, block),
    priceNum: Number(first(/"volume":(\d+(?:\.\d+)?)/, block).replace(',', '.') || 0),
    published: first(/"dateStart":"([^"]+)"/, block),
    deadline: first(/"dateStop":"([^"]+)"/, block),
    status: first(/"State":\{"constant":"[^"]*","id":\d+,"name":"([^"]+)"/, block)
      || first(/>(Несостоявшийся|Состоявшийся|Открытый|Закрытый)</, block),
    url: lotHref ? 'https://mp.kz' + lotHref[1] : ''
  };
}

function parseList(html) {
  const blocks = html.match(/<tender-row[\s\S]*?<\/tender-row>|<tender-lot-row[\s\S]*?<\/tender-lot-row>/g) || [];
  const out = [];
  const seen = new Set();
  for (const b of blocks) {
    const row = parseBlock(b);
    if (!row.id || !row.title || seen.has(row.id)) continue;
    seen.add(row.id);
    out.push(row);
  }
  return out;
}

async function collect(ctx) {
  const { settings, keywords, enterprises, log } = ctx;
  const client = new ThrottledClient({
    minInterval: Math.max(0, Number(settings.intervalMs) || 900),
    timeout: Number(settings.timeoutMs) || 20000,
    browser: true
  });
  const kw = (keywords.keywords || []).filter(k => k.kind !== 'composite');
  const searches = [...new Set(kw.map(k => k.search).filter(Boolean))];
  const maxPages = Math.max(1, Number(settings.mpMaxPages || 2));
  const records = [];
  let requests = 0, found = 0, errors = 0;
  // MP.kz отдаёт и старые лоты: не храним завершённые старше archiveDepthDays.
  const keepDays = Math.max(0, Number(settings.archiveDepthDays) || 30);
  const cutoff = new Date(Date.now() - keepDays * 86400000).toISOString().slice(0, 10);
  for (const term of searches) {
    for (let page = 1; page <= maxPages; page++) {
      const url = BASE + '?' + new URLSearchParams({ keyword: term, page: String(page), sort: '2' }).toString();
      const t0 = Date.now();
      requests++;
      let res;
      try {
        res = await client.getText(url);
      } catch (e) {
        errors++;
        log.push({ source: NAME, url, http: 0, error: String(e && e.message || e).slice(0, 200), ms: Date.now() - t0 });
        break;
      }
      log.push({ source: NAME, url, http: res.status, bytes: (res.body || '').length, ms: Date.now() - t0, term, page });
      if (!res.ok) { errors++; break; }
      const rows = parseList(res.body || '');
      found += rows.length;
      for (const row of rows) {
        const dl = /^(\d{4}-\d{2}-\d{2})/.exec(row.deadline || '');
        if (dl && dl[1] < cutoff && !/открыт/i.test(row.status || '')) continue;
        const matched = (TM.matchEntries ? TM.matchEntries(row.title, keywords.keywords || []) : []).map(x => x.label || x);
        if (settings.requireKeyword && !matched.length) continue;
        const rec = makeRecord(Object.assign({}, row, {
          platformCode: 'MP', platformName: 'MP.kz', platformUrl: 'https://mp.kz',
          source: NAME, sourceName: 'Торговая площадка MP.kz', law: 'mp', matched
        }));
        matchEnterprise(rec, enterprises);
        records.push(rec);
      }
      if (rows.length < 5) break;
    }
  }
  return { name: NAME, records, requests, found, errors, available: requests > 0 && !errors };
}

module.exports = { NAME, collect, parseList, parseBlock };

#!/usr/bin/env node
/* Экспериментальный прямой поиск ЕСЗ/Госзакупок РК (old.goszakup.gov.kz).
 * Публичная форма: /ru/search/lots?filter[end_date_from]=dd.mm.yyyy&filter[end_date_to]=...
 * Точные селекторы выдачи заранее не известны (хост недоступен из сети разработки),
 * поэтому адаптер осторожный: если хост доступен, разбираем толькоAnchor'ы,
 * прошедшие фильтр ключевых слов; иначе честный статус unreachable. */
'use strict';

const { ThrottledClient } = require('../../lib/throttle.js');
const { makeRecord, matchEnterprise, TM } = require('./common.js');

const NAME = 'goszakup-direct';
const BASE = 'https://old.goszakup.gov.kz/ru/search/lots';

function dmy(d) {
  const p = String(d).split('.');
  return (p[0] || '').padStart(2, '0') + '.' + (p[1] || '').padStart(2, '0') + '.' + (p[2] || '');
}
function dmyFromIso(iso) {
  const d = new Date(iso + 'T00:00:00Z');
  return dmy(String(d.getUTCDate()) + '.' + String(d.getUTCMonth() + 1) + '.' + d.getUTCFullYear());
}

async function collect(ctx) {
  const { settings, keywords, enterprises, log } = ctx;
  const client = new ThrottledClient({
    minInterval: 5000, // robots.txt портала просит задержку 5 секунд
    timeout: Number(settings.timeoutMs) || 20000,
    browser: true
  });
  const days = Math.max(1, Number(settings.activeDepthDays || 0) + 14);
  const from = new Date(Date.now());
  const to = new Date(Date.now() + days * 86400000);
  const maxPages = Math.max(1, Number(settings.goszakupMaxPages || 1));
  const records = [];
  let requests = 0, found = 0, errors = 0, reachable = false;
  for (let page = 1; page <= maxPages; page++) {
    const url = BASE + '?' + new URLSearchParams({
      'filter[end_date_from]': dmyFromIso(from.toISOString().slice(0, 10)),
      'filter[end_date_to]': dmyFromIso(to.toISOString().slice(0, 10)),
      count_record: '50',
      page: String(page)
    }).toString();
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
    log.push({ source: NAME, url, http: res.status, bytes: (res.body || '').length, ms: Date.now() - t0, page });
    if (!res.ok) { errors++; break; }
    reachable = true;
    const html = res.body || '';
    const anchors = [...html.matchAll(/<a[^>]+href="(\/ru\/[^"]*)"[^>]*>([\s\S]*?)<\/a>/g)];
    const seen = new Set();
    for (const m of anchors) {
      const href = m[1];
      const text = String(m[2]).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
      if (text.length < 12 || !/lot|announce|trd|purchase/i.test(href)) continue;
      const matched = (TM.matchEntries ? TM.matchEntries(text, keywords.keywords || []) : []).map(x => x.label || x);
      if (settings.requireKeyword && !matched.length) continue;
      const id = 'GZ:' + href.replace(/[^0-9]/g, '').slice(0, 18);
      if (seen.has(id)) continue;
      seen.add(id);
      found++;
      const rec = makeRecord({
        id, regNumber: id, title: text,
        customer: '', customerInn: '', priceNum: 0,
        published: new Date().toISOString().slice(0, 10), deadline: '',
        status: 'Поиск по дате окончания (ЕСЗ)',
        url: 'https://old.goszakup.gov.kz' + href,
        platformCode: 'GZ', platformName: 'ЕСЗ / Госзакупки РК',
        platformUrl: 'https://www.goszakup.gov.kz',
        source: NAME, sourceName: 'Портал госзакупок РК (публичный поиск)', law: 'gzk', matched
      });
      matchEnterprise(rec, enterprises);
      records.push(rec);
    }
    if (!anchors.length) break;
  }
  return { name: NAME, records, requests, found, errors, available: reachable && requests > 0 && !errors };
}

module.exports = { NAME, collect };

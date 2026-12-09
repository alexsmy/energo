#!/usr/bin/env node
/* Публичный внешний поиск портала «Самрук-Казына» (zakup.sk.kz).
 * POST /eprocsearch/api/external/plan-items/filter?page=N&size=S — отвечает без
 * авторизации и содержит планы закупок компаний группы (заказчик, TRU, сумма). */
'use strict';

const { ThrottledClient } = require('../../lib/throttle.js');
const { makeRecord, matchEnterprise, TM } = require('./common.js');

const NAME = 'samruk-direct';
const API = 'https://zakup.sk.kz/eprocsearch/api/external/plan-items/filter';

function planDate(durationMonth) {
  const m = /^(\d{2})\.(\d{4})$/.exec(String(durationMonth || '').trim());
  if (!m) return '';
  return m[2] + '-' + m[1] + '-01';
}

async function collect(ctx) {
  const { settings, keywords, enterprises, log } = ctx;
  const client = new ThrottledClient({
    minInterval: Math.max(0, Number(settings.intervalMs) || 900),
    timeout: Number(settings.timeoutMs) || 20000
  });
  const size = Math.max(10, Number(settings.samrukPageSize || 50));
  const maxPages = Math.max(1, Number(settings.samrukMaxPages || 2));
  const records = [];
  let requests = 0, found = 0, errors = 0;
  for (let page = 1; page <= maxPages; page++) {
    const url = API + '?' + new URLSearchParams({ page: String(page), size: String(size) }).toString();
    const t0 = Date.now();
    requests++;
    let res;
    try {
      res = await client.postJson(url, {});
    } catch (e) {
      errors++;
      log.push({ source: NAME, url, http: 0, error: String(e && e.message || e).slice(0, 200), ms: Date.now() - t0 });
      break;
    }
    const body = Array.isArray(res.body) ? res.body : [];
    log.push({ source: NAME, url, http: res.status, bytes: (res.body || '').length ? JSON.stringify(res.body).length : 0, ms: Date.now() - t0, page });
    if (!res.ok) { errors++; break; }
    found += body.length;
    for (const row of body) {
      const title = String(row.brief || row.truName || '').replace(/\s+/g, ' ').trim();
      if (!title) continue;
      const matched = (TM.matchEntries ? TM.matchEntries(title, keywords.keywords || []) : []).map(x => x.label || x);
      if (settings.requireKeyword && !matched.length) continue;
      const rec = makeRecord({
        id: 'SKPI:' + row.id,
        regNumber: row.advertNumber ? 'SK-A:' + row.advertNumber : 'SKPI:' + row.id,
        title,
        customer: String(row.client || row.organizer || ''),
        customerInn: '',
        priceNum: Number(row.sumTruNoNds || row.price || 0),
        published: planDate(row.durationMonth),
        deadline: '',
        status: 'План закупок · ' + String(row.lotStatus || row.planItemStatus || ''),
        url: 'https://zakup.sk.kz/#/ext?tabs=plan',
        platformCode: 'SK', platformName: 'Закупки «Самрук-Казына»',
        platformUrl: 'https://zakup.sk.kz',
        source: NAME, sourceName: 'Портал закупок «Самрук-Казына»', law: 'sk', matched
      });
      matchEnterprise(rec, enterprises);
      records.push(rec);
    }
    if (body.length < size) break;
  }
  return { name: NAME, records, requests, found, errors, available: requests > 0 && !errors };
}

module.exports = { NAME, collect, planDate };

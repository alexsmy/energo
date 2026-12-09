#!/usr/bin/env node
/* Сбор закупок Казахстана: ЕСЗ (goszakup.gov.kz), закупки «Самрук-Казына», MP.kz.
 * Изолированный контур: читает и пишет только data/kz/*, не трогает РФ-данные.
 * При недоступности площадок предыдущие записи НЕ удаляются, статус честно пишет reason.
 */
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const DATA = path.join(ROOT, 'data', 'kz');
const settings = JSON.parse(fs.readFileSync(path.join(DATA, 'tender-settings.json'), 'utf8'));
const keywords = JSON.parse(fs.readFileSync(path.join(DATA, 'tender-keywords.json'), 'utf8'));
const audit = JSON.parse(fs.readFileSync(path.join(DATA, 'etp-audit.json'), 'utf8'));
const enterprises = JSON.parse(fs.readFileSync(path.join(DATA, 'tender-enterprises.json'), 'utf8'));
const TM = require('../js/kz/text-match.js');

const args = new Set(process.argv.slice(2));
const dry = args.has('--dry-run');
const offline = args.has('--refilter') || args.has('--offline');
const force = args.has('--force');
const verbose = args.has('--verbose');

const baseKeywords = (keywords.keywords || []).filter(k => k.kind !== 'composite');
const searches = [...new Set(baseKeywords.map(k => k.search).filter(Boolean))];
const sources = (settings.sourcePriority || []).map(id => {
  const s = (settings.sources || []).find(x => x.id === id) || {};
  const p = (audit.platforms || []).find(x => x.code === (id === 'goszakup-kz' ? 'GZ' : id === 'samruk-kz' ? 'SK' : id === 'mp-kz' ? 'MP' : 'KZ')) || {};
  return { id, name: s.name || id, urlTemplate: p.urlTemplate || s.url || '', budget: (settings.requestBudget || {})[id] || 20 };
});

function today() {
  return new Date().toLocaleDateString('ru-RU', { timeZone: 'Europe/Moscow' });
}

function plan() {
  console.log('План сбора закупок Казахстана (без сети):');
  console.log('  Базовых слов:', baseKeywords.length, '| уникальных запросов в API:', searches.length);
  console.log('  Предприятий в поиске:', (enterprises.items || []).length);
  for (const s of sources) {
    const need = searches.length * (settings.maxPages || 3);
    console.log('  ' + s.id + ': ' + Math.min(need, s.budget) + ' запросов из ' + s.budget + ' бюджета');
  }
  console.log('  Итого максимум:', sources.reduce((n, s) => n + Math.min(searches.length * (settings.maxPages || 3), s.budget), 0));
}

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

async function fetchText(url, timeoutMs) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), timeoutMs || settings.timeoutMs || 15000);
  try {
    const res = await fetch(url, {
      signal: ctl.signal,
      redirect: 'follow',
      headers: { 'user-agent': 'Mozilla/5.0 (compatible; EnergoKZ/1.0)', 'accept': 'text/html,application/json;q=0.9' }
    });
    const text = await res.text();
    return { status: res.status, text, url: res.url };
  } finally {
    clearTimeout(timer);
  }
}

function extractRows(text) {
  try {
    const data = JSON.parse(text);
    const arr = Array.isArray(data) ? data
      : (data.data && Array.isArray(data.data) ? data.data
      : (data.items && Array.isArray(data.items) ? data.items
      : (data.results && Array.isArray(data.results) ? data.results : [])));
    return arr.map(r => ({
      title: r.name || r.title || r.subject || r.description || '',
      customer: r.customerName || r.customer || r.organizerName || '',
      published: r.publishDate || r.published || r.createDate || '',
      deadline: r.endDate || r.deadline || '',
      url: r.link || r.url || '',
      id: r.id || r.number || r.regNumber || ''
    }));
  } catch (e) {
    // Минимальный HTML-фолбэк только по явным карточкам объявлений.
    const out = [];
    const re = /<a[^>]+href="([^"]+)"[^>]*>([\s\S]{5,300}?)<\/a>/g;
    let m;
    while ((m = re.exec(text)) && out.length < 30) {
      const title = String(m[2]).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
      if (title.length < 12) continue;
      out.push({ title, customer: '', published: '', deadline: '', url: m[1], id: '' });
    }
    return out;
  }
}

function normalize(row, source, platformCode) {
  const title = String(row.title || '').replace(/\s+/g, ' ').trim();
  if (!title) return null;
  const matched = TM.matchEntries ? TM.matchEntries(title, keywords.keywords || []) : [];
  if (settings.requireKeyword && !matched.length) return null;
  const url = /^https?:\/\//i.test(String(row.url || '')) ? row.url : '';
  if (!url) return null;
  const published = /^\d{4}-\d{2}-\d{2}/.test(String(row.published)) ? String(row.published).slice(0, 10) : '';
  const deadline = /^\d{4}-\d{2}-\d{2}/.test(String(row.deadline)) ? String(row.deadline).slice(0, 10) : '';
  const id = String(row.id || '').trim() || ('KZ-' + Buffer.from(url).toString('base64url').slice(0, 16));
  return {
    id, regNumber: id, externalId: id, title,
    customer: String(row.customer || '').trim(), customerInn: '', customerCode: '',
    matchedOrgId: '', matchedOrgName: '',
    platformCode, platformName: source.name, platformUrl: url,
    source: source.id, sourceName: source.name, law: 'kz',
    price: '', priceNum: 0, published, deadline, updated: published,
    status: '', stage: 1, phase: 'active', url,
    keywords: matched.map(x => x.label || x), matchedKeywords: matched.map(x => x.label || x),
    enterpriseIds: [], foundAt: new Date().toISOString(), lastSeen: new Date().toISOString(),
    sources: [{ source: source.id, sourceName: source.name, platformCode, platformName: source.name, url }],
    isNew: false
  };
}

function matchEnterprise(rec) {
  const text = (rec.title + ' ' + rec.customer).toLowerCase();
  for (const e of enterprises.items || []) {
    const names = [e.name, e.query, ...(e.aliases || [])].filter(Boolean).map(x => String(x).toLowerCase());
    if (names.some(n => n.length > 3 && text.includes(n))) {
      rec.matchedOrgId = e.id; rec.matchedOrgName = e.name; rec.enterpriseIds = [e.id];
      return;
    }
  }
}

async function main() {
  if (dry) { plan(); return; }
  if (offline) {
    console.log('Офлайн-режим: сеть не используется, существующие записи сохранены.');
    return;
  }

  const log = [];
  const collected = [];
  const sourceStatus = [];
  let requests = 0;
  for (const s of sources) {
    let ok = 0, found = 0, error = '';
    const limit = Math.min(s.budget, searches.length * (settings.maxPages || 3));
    // Быстрый preflight: если хост недоступен, не тратим бюджет на 24 запроса.
    let pre;
    try { pre = await fetchText(s.urlTemplate.replace('{q}', encodeURIComponent('турбина')), 5000); }
    catch (e) { pre = { status: 0, text: '', error: String(e && e.message || e) }; }
    log.push({ source: s.id, url: s.urlTemplate, http: pre.status, bytes: pre.text.length, phase: 'preflight' });
    if (pre.status !== 200) {
      error = pre.status ? 'http ' + pre.status : (pre.error || 'unreachable');
      sourceStatus.push({ id: s.id, name: s.name, status: 'unreachable', requests: 0, found: 0, taken: 0, error });
      console.log('  ' + s.id + ': недоступен (' + error + '), пропущен');
      continue;
    }
    for (const term of searches.slice(0, limit)) {
      if (requests >= limit) break;
      const url = s.urlTemplate.replace('{q}', encodeURIComponent(term));
      requests++;
      try {
        const res = await fetchText(url);
        log.push({ source: s.id, url: res.url, http: res.status, bytes: res.text.length, term });
        if (verbose) console.log(s.id, term, res.status, res.text.length);
        if (res.status !== 200) { error = 'http ' + res.status; continue; }
        const rows = extractRows(res.text);
        found += rows.length;
        for (const row of rows) {
          const rec = normalize(row, s, s.id === 'goszakup-kz' ? 'GZ' : s.id === 'samruk-kz' ? 'SK' : 'MP');
          if (rec) { matchEnterprise(rec); collected.push(rec); ok++; }
        }
      } catch (e) {
        error = String(e && e.message || e).slice(0, 200);
        log.push({ source: s.id, url, http: 0, error });
      }
      await sleep(settings.intervalMs || 900);
    }
    sourceStatus.push({ id: s.id, name: s.name, status: ok || found ? 'ok' : (error ? 'unreachable' : 'empty'), requests, found, taken: ok, error });
  }

  const prev = JSON.parse(fs.readFileSync(path.join(DATA, 'tenders.json'), 'utf8'));
  const keep = force ? [] : (prev.records || []);
  const byId = new Map(keep.map(r => [r.id, r]));
  for (const r of collected) if (!byId.has(r.id)) byId.set(r.id, r);
  const records = [...byId.values()];
  const now = new Date().toISOString();
  fs.writeFileSync(path.join(DATA, 'tenders.json'), JSON.stringify({
    updated: now, count: records.length, records
  }, null, 2) + '\n');
  fs.writeFileSync(path.join(DATA, 'tenders-status.json'), JSON.stringify({
    lastRun: now, mode: records.length ? 'live' : 'offline',
    total: records.length, unique: records.length, count: records.length,
    active: records.filter(r => r.phase !== 'archive').length,
    archive: records.filter(r => r.phase === 'archive').length,
    partial: records.length === 0,
    reason: records.length ? '' : 'Казахстанские площадки недоступны из текущей сети; выдача не изменена.',
    sources: sourceStatus,
    modes: settings.modes || []
  }, null, 2) + '\n');
  fs.writeFileSync(path.join(DATA, 'collect-log-kz.json'), JSON.stringify({
    updated: now, requests, log
  }, null, 2) + '\n');
  console.log('Сбор KZ: найдено ' + collected.length + ', в файле ' + records.length + ', запросов ' + requests);
  for (const s of sourceStatus) console.log('  ' + s.id + ': ' + s.status + ' (' + s.found + '/' + s.taken + ')' + (s.error ? ' ' + s.error : ''));
}

main().catch(e => { console.error(e); process.exitCode = 1; });

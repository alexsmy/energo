#!/usr/bin/env node
/* Сбор закупок Казахстана через прямые парсеры казахстанских площадок.
 * Изолированный контур: читает и пишет только data/kz/*, не трогает РФ-данные.
 * При недоступности площадки предыдущие записи НЕ удаляются, статус честный.
 *
 * Запуск:
 *   node scripts/collect-kz-tenders.js --dry-run   план без сети
 *   node scripts/collect-kz-tenders.js             живой сбор
 *   node scripts/collect-kz-tenders.js --offline   сеть не используется
 */
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const DATA = path.join(ROOT, 'data', 'kz');

const args = new Set(process.argv.slice(2));
const dry = args.has('--dry-run');
const offline = args.has('--refilter') || args.has('--offline');
const force = args.has('--force');

const settings = JSON.parse(fs.readFileSync(path.join(DATA, 'tender-settings.json'), 'utf8'));
const keywords = JSON.parse(fs.readFileSync(path.join(DATA, 'tender-keywords.json'), 'utf8'));
const enterprises = JSON.parse(fs.readFileSync(path.join(DATA, 'tender-enterprises.json'), 'utf8'));

const ADAPTERS = {
  'mp-direct': require('./sources/kz/mp-direct.js'),
  'samruk-direct': require('./sources/kz/samruk-direct.js'),
  'goszakup-direct': require('./sources/kz/goszakup-direct.js')
};

function nowIso() { return new Date().toISOString(); }
function readJson(file, fallback) {
  try { return JSON.parse(fs.readFileSync(path.join(DATA, file), 'utf8')); }
  catch (e) { return fallback; }
}

function plan() {
  const kw = (keywords.keywords || []).filter(k => k.kind !== 'composite');
  console.log('План сбора закупок Казахстана (без сети):');
  console.log('  Базовых слов:', kw.length, '| предприятий в привязке:', (enterprises.items || []).length);
  for (const id of (settings.sourcePriority || [])) {
    const a = ADAPTERS[id];
    if (!a) { console.log('  ' + id + ': адаптер не найден'); continue; }
    const budget = (settings.requestBudget || {})[id] || 20;
    console.log('  ' + id + ': бюджет ' + budget + ' запросов');
  }
  const total = (settings.sourcePriority || []).reduce((n, id) => n + ((settings.requestBudget || {})[id] || 20), 0);
  console.log('  Итого максимум:', total, 'запросов');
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
  for (const id of (settings.sourcePriority || [])) {
    const adapter = ADAPTERS[id];
    if (!adapter || typeof adapter.collect !== 'function') {
      sourceStatus.push({ id, name: id, status: 'missing-adapter', requests: 0, found: 0, taken: 0, error: 'нет адаптера' });
      continue;
    }
    const before = log.length;
    let result;
    try {
      result = await adapter.collect({ settings, keywords, enterprises, log });
    } catch (e) {
      result = { name: id, records: [], requests: 0, found: 0, errors: 1, error: String(e && e.message || e).slice(0, 200) };
      log.push({ source: id, http: 0, error: result.error });
    }
    const mine = log.slice(before);
    let status = 'error';
    if (result && !result.error) {
      if (!(result.requests > 0)) status = 'unreachable';
      else if (result.errors > 0) status = 'error';
      else status = (result.records || []).length ? 'ok' : 'empty';
    }
    sourceStatus.push({
      id, name: result && result.name || id, status,
      requests: (result && result.requests) || 0,
      found: (result && result.found) || 0,
      taken: (result && (result.records || []).length) || 0,
      error: result && result.error || '',
      log: mine.length
    });
    collected.push(...(result && result.records || []));
    if (result && result.errors) console.log('  ' + id + ': ошибок ' + result.errors);
  }

  const prev = readJson('tenders.json', { records: [] });
  const keep = force ? [] : (prev.records || []);
  const byId = new Map(keep.map(r => [r.id, r]));
  for (const r of collected) {
    if (byId.has(r.id)) {
      const old = byId.get(r.id);
      old.lastSeen = nowIso();
      // Пустые поля не перезаписываем, как в РФ-коллекторе.
      for (const f of ['title', 'customer', 'customerInn', 'price', 'priceNum', 'published', 'deadline', 'status', 'url']) {
        if (!old[f] && r[f]) old[f] = r[f];
      }
      continue;
    }
    byId.set(r.id, r);
  }
  const records = [...byId.values()];
  const now = nowIso();
  fs.writeFileSync(path.join(DATA, 'tenders.json'), JSON.stringify({
    updated: now, count: records.length, records
  }, null, 2) + '\n');
  const active = records.filter(r => r.phase !== 'archive').length;
  fs.writeFileSync(path.join(DATA, 'tenders-status.json'), JSON.stringify({
    lastRun: now,
    mode: collected.length ? 'live' : (records.length ? 'live' : 'offline'),
    total: records.length, unique: records.length, count: records.length,
    active, archive: records.length - active,
    partial: collected.length === 0,
    reason: collected.length ? '' : 'Казахстанские площадки недоступны из текущей сети; выдача не изменена.',
    sources: sourceStatus, modes: settings.modes || []
  }, null, 2) + '\n');
  fs.writeFileSync(path.join(DATA, 'collect-log-kz.json'), JSON.stringify({
    updated: now, sources: sourceStatus, log
  }, null, 2) + '\n');
  const reqs = sourceStatus.reduce((n, s) => n + (s.requests || 0), 0);
  console.log('Сбор KZ: найдено ' + collected.length + ', в файле ' + records.length + ', запросов ' + reqs);
  for (const s of sourceStatus) console.log('  ' + s.id + ': ' + s.status + ' (запросов ' + s.requests + ', найдено ' + s.found + ', взято ' + s.taken + ')' + (s.error ? ' ' + s.error : ''));
}

(async () => { main(); })().catch(e => { console.error(e); process.exitCode = 1; });

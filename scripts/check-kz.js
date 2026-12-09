#!/usr/bin/env node
/* Локальные проверки казахстанского контура без сети. */
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const errors = [];
let checks = 0;

function read(p) { return fs.readFileSync(path.join(ROOT, p), 'utf8'); }
function check(cond, msg) { checks++; if (!cond) errors.push(msg); }

function tsv(file, cols) {
  const rows = read(file).split(/\r?\n/).filter(l => l.trim() && !l.trim().startsWith('#'));
  const head = rows.shift().split('|');
  check(head.length === cols, file + ': ожидается ' + cols + ' колонок, получено ' + head.length);
  return rows.map((l, i) => {
    const cells = l.split('|');
    check(cells.length === cols, file + ':' + (i + 2) + ': ' + cells.length + ' колонок');
    const o = {}; head.forEach((h, j) => { o[h] = (cells[j] || '').trim(); });
    return o;
  });
}

const entities = tsv('data/kz/entities.tsv', 31);
const plants = tsv('data/kz/plants.tsv', 9).map(p => ({ ...p, kind: 'plant' }));
const all = entities.concat(plants);
const ids = new Set();
for (const it of all) {
  check(!ids.has(it.id), 'дубль id ' + it.id);
  ids.add(it.id);
  check(!/[\u4e00-\u9fff\uac00-\ud7af]/.test(JSON.stringify(it)), 'CJK в ' + it.id);
  if (it.kind === 'plant' || it.id.startsWith('P-')) continue;
  const bin = it.inn || '';
  check(bin === 'не подтверждены' || /^\d{12}$/.test(bin), 'БИН ' + it.id + ': ' + bin);
  for (const f of ['site', 'procUrl', 'email']) {
    const v = it[f];
    if (!v || v === 'не подтверждены') continue;
    const safeMail = v.split(';').map(s => s.trim()).filter(Boolean)
      .every(e => /^[^@\s<>]+@[^@\s<>]+\.[a-z]{2,}$/i.test(e));
    check(/^(https?:\/\/|mailto:|tel:)/i.test(v) || (f === 'email' && safeMail),
      it.id + ': unsafe ' + f + '=' + v);
  }
}
for (const it of all) if (it.parent) check(ids.has(it.parent), 'неизвестный parent ' + it.parent + ' у ' + it.id);

for (const name of fs.readdirSync(path.join(ROOT, 'data/kz'))) {
  if (!name.endsWith('.json')) continue;
  try { JSON.parse(read('data/kz/' + name)); } catch (e) { errors.push('JSON ' + name + ': ' + e.message); }
  checks++;
}

const manifest = JSON.parse(read('version-kz.json'));
const bundle = read('js/kz/data.js');
const meta = JSON.parse(bundle.match(/window\.KZ_REGISTRY = (\{[\s\S]*\});/)[1]).meta;
check(manifest.version === meta.version, 'версии version-kz.json и js/kz/data.js разъехались');
check(!manifest.version.includes('undefined'), 'пустая версия KZ');

const rf = read('index.html');
const kz = read('index_kz.html');
check(rf.includes('href="index_kz.html"'), 'В index.html нет ссылки на index_kz.html');
check(kz.includes('href="index.html"'), 'В index_kz.html нет ссылки на index.html');
for (const f of [rf, kz]) {
  check(f.includes('css/country-switch.css'), 'не подключён css/country-switch.css');
  check(!/javascript:|data:text\/html/i.test(f), 'опасная схема в странице');
}
const refs = [...kz.matchAll(/(?:src|href)="((?:js|css)\/[^"?]+)/g)].map(m => m[1]);
for (const ref of refs) check(fs.existsSync(path.join(ROOT, ref)), 'нет файла ' + ref);

const codeFiles = ['js/kz/app.js', 'js/kz/tenders.js', 'js/kz/favorites.js', 'js/kz/print.js', 'build-kz.js', 'scripts/collect-kz-tenders.js'];
for (const f of codeFiles) {
  check(!/[\u4e00-\u9fff\uac00-\ud7af]/.test(read(f)), 'CJK в ' + f);
  check(!/window\.REGISTRY|window\.TENDER_DATA/.test(read(f)), 'утечка РФ-глобала в ' + f);
}

if (errors.length) {
  console.error('ПРОВЕРКА KZ: ошибок ' + errors.length);
  errors.forEach(e => console.error(' - ' + e));
  process.exitCode = 1;
} else {
  console.log('OK KZ: ' + checks + ' проверок, ' + all.length + ' записей, версия ' + manifest.version);
}

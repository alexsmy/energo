#!/usr/bin/env node
/* Проверки клиентского сбора посещений: только продакшн-домен, без секретов в репозитории. */
'use strict';
const fs = require('fs');
const path = require('path');
const assert = require('assert');
const ROOT = path.join(__dirname, '..');
const js = fs.readFileSync(path.join(ROOT, 'js', 'visits.js'), 'utf8');
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'visits-config.json'), 'utf8'));
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const kz = fs.readFileSync(path.join(ROOT, 'js', 'kz', 'visits.js'), 'utf8');
const kzHtml = fs.readFileSync(path.join(ROOT, 'index_kz.html'), 'utf8');
const plugin = ['wp-plugin/energo-visits/energo-visits.php',
  'wp-plugin/energo-visits/includes/class-ev-activator.php',
  'wp-plugin/energo-visits/includes/class-ev-inbox.php',
  'wp-plugin/energo-visits/includes/class-ev-store.php',
  'wp-plugin/energo-visits/includes/class-ev-telegram.php',
  'wp-plugin/energo-visits/includes/class-ev-admin.php']
  .map(f => fs.readFileSync(path.join(ROOT, f), 'utf8')).join('\n');
let passed = 0;
function test(name, fn) {
  try { fn(); console.log('ok   ' + name); passed++; }
  catch (e) { console.error('FAIL ' + name + ': ' + (e && e.message)); process.exitCode = 1; }
}

test('трекер подключён только на главной странице', () => {
  assert.match(html, /<script src="js\/visits\.js\?v=/);
  assert.match(js, /alexsmy\.github\.io\/energo\/index\.html/);
});

test('локальные и тестовые заходы не отправляются', () => {
  assert.match(js, /if \(!PROD\) return/);
  assert.match(js, /^  var PROD =/m);
});

test('endpoint один — WordPress на nppuast.com, из конфига', () => {
  assert.equal(cfg.endpoint, 'https://nppuast.com/wp-admin/admin-ajax.php?action=energo_visit');
  assert.equal(cfg.githubDispatch, undefined, 'GitHub-канал должен быть удалён');
  const all = JSON.stringify(cfg);
  assert.ok(!/workers\.dev|bot-29-nx0w|api\.github\.com/.test(all), 'в конфиге остались старые каналы');
  assert.match(js, /data\/visits-config\.json/);
  assert.match(js, /c\.endpoint/);
  assert.ok(!js.includes('visitsToken'), 'токен в localStorage удалён');
  assert.ok(!/repository_dispatch|client_payload/.test(js), 'GitHub dispatch удалён');
  assert.equal(cfg.timeoutMs, 5000);
});

test('если канал висит, есть таймаут, чанкование, backoff и outbox', () => {
  assert.match(js, /AbortController/);
  assert.match(js, /timeoutMs/);
  assert.match(js, /MAX_CHUNK_BYTES = 32 \* 1024/);
  assert.match(js, /function chunk\(/);
  assert.match(js, /retryDelay = Math\.min\(60000, retryDelay \* 2\)/);
  assert.match(js, /energo-visit-outbox/);
  assert.ok(!js.includes('visitsEndpoint'), 'query-оверрайд удалён: телеметрия не должна уходить на чужой хост');
  assert.match(js, /flushing = true/);
  assert.match(js, /flushAgain/);
  assert.ok(!js.includes('endpointIndex'), 'переключение каналов удалено');
});

test('каждое событие имеет стабильный event_id для дедупликации на сервере', () => {
  assert.match(js, /ev\.eid = uuid\(\)/);
  assert.match(js, /ev\.eid/);
});

test('в клиентском коде нет токенов Telegram и GitHub', () => {
  assert.ok(!/TELEGRAM_BOT_TOKEN|bot[0-9]{6,}:|ghp_|github_pat_/i.test(js), 'найден секрет в js/visits.js');
  assert.ok(!/TELEGRAM_BOT_TOKEN|bot[0-9]{6,}:|ghp_|github_pat_/i.test(JSON.stringify(cfg)), 'найден секрет в конфиге');
});

test('собираются все нужные группы событий', () => {
  for (const type of ['session', 'tab', 'click', 'search', 'link']) {
    assert.ok(js.includes("push('" + type + "'"), 'нет события ' + type);
  }
  assert.match(js, /browserOf|osOf|deviceOf/);
  assert.match(js, /navigator\.connection/);
  assert.ok(!js.includes('IntersectionObserver'), 'просмотр мини-карточек не должен быть событием');
  assert.match(js, /kind: 'org_card'/, 'нет клика по карточке организации');
  assert.match(js, /kind: 'tender_card'/, 'нет клика по карточке закупки');
  assert.match(js, /data-kw/);
  assert.match(js, /sendBeacon/);
  assert.match(js, /seenPct/);
  assert.match(js, /push\('link'/, 'нет учёта кликов по ссылкам/скачиваниям');
  assert.match(js, /utm_source/, 'нет UTM-полей');
  assert.match(js, /hasInteracted/);
  assert.match(js, /isHeadless/);
});

test('потоки разделены: energo-rus и energo-kz', () => {
  assert.match(js, /var SITE = 'energo-rus'/);
  assert.match(kz, /var SITE = 'energo-kz'/);
  assert.match(js, /ev\.site = SITE/);
  assert.match(kz, /ev\.site = SITE/);
  assert.ok(js.includes("schema: 'energo-visits-v1', site: SITE"), 'нет метки сайта в теле запроса РФ');
  assert.ok(kz.includes("schema: 'energo-visits-v1', site: SITE"), 'нет метки сайта в теле запроса KZ');
  assert.match(plugin, /energo-rus/);
  assert.match(plugin, /energo-kz/);
  assert.match(plugin, /function site_of|function site_label/);
});

test('KZ-трекер включён только на index_kz.html и шлёт на тот же endpoint', () => {
  assert.match(kzHtml, /<script src="js\/kz\/visits\.js\?v=/);
  assert.match(kz, /alexsmy\.github\.io\/energo\/index_kz\.html/);
  assert.match(kz, /if \(!PROD\) return/);
  assert.match(kz, /data\/visits-config\.json/);
  assert.ok(!/workers\.dev|api\.github\.com|repository_dispatch/.test(kz), 'новый канал не должен появиться');
  assert.ok(!js.includes('index_kz'), 'РФ-клиент не должен срабатывать на KZ-странице');
});

test('заход на index_kz даёт отдельное сообщение в Telegram', () => {
  assert.match(plugin, /tg_notify_visit/);
  assert.match(plugin, /site_visit\(/);
  assert.match(plugin, /new_sessions/);
  assert.match(plugin, /ENERGO KZ|site_label/);
  assert.match(plugin, /site VARCHAR\(24\)/);
  assert.match(plugin, /site_counts\(/);
  assert.match(plugin, /define\( 'EV_VERSION', '2\.3\.0' \)/);
});

test('клики по карточкам учитываются на обеих страницах', () => {
  for (const src of [js, kz]) {
    assert.match(src, /kind: 'org_card'/);
    assert.match(src, /kind: 'tender_card'/);
    assert.match(src, /kind: 'map_marker'/);
  }
  assert.ok(kz.includes("'energo-kz-visit-session'"), 'у KZ должна быть своя сессия');
});

if (!process.exitCode) console.log('\nПроверки логирования посещений пройдены: ' + passed);

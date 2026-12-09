/* Минимальный DOM-стенд: проверяет, что KZ-скрипты инициализируются без runtime-ошибок.
 * Не заменяет браузер, но ловит опечатки в ID/глобалах. */
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.join(__dirname, '..');
const cache = new Map();

function proxyEl(id) {
  const target = { id, tagName: 'DIV', hidden: false, value: '', checked: false, textContent: '', innerHTML: '', title: '' };
  const handlers = {
    get(t, p) {
      if (p in t) return t[p];
      if (p === 'classList') return { add() {}, remove() {}, toggle() {}, contains() { return false; } };
      if (p === 'dataset') return new Proxy({}, { get: () => '', set: () => true });
      if (p === 'style') return new Proxy({}, { get: (_, k) => (['setProperty', 'removeProperty', 'getPropertyValue'].includes(k) ? () => '' : ''), set: () => true });
      if (p === 'children' || p === 'childNodes') return [];
      if (p === 'getBoundingClientRect') return () => ({ top: 0, left: 0, width: 100, height: 40, bottom: 40, right: 100 });
      if (p === 'getAttribute') return () => '';
      if (p === 'setAttribute' || p === 'removeAttribute' || p === 'addEventListener' || p === 'removeEventListener') return () => {};
      if (p === 'appendChild' || p === 'insertBefore' || p === 'replaceChild') return (x) => x;
      if (p === 'removeChild') return () => {};
      if (p === 'querySelector') return () => proxyEl('q');
      if (p === 'querySelectorAll') return () => [];
      if (p === 'closest') return () => null;
      if (p === 'click' || p === 'focus' || p === 'blur' || p === 'scrollIntoView' || p === 'scrollTo') return () => {};
      if (p === 'contains') return () => false;
      if (p === 'scrollWidth' || p === 'clientWidth' || p === 'offsetWidth') return 100;
      return () => {};
    },
    set(t, p, v) { t[p] = v; return true; }
  };
  return new Proxy(target, handlers);
}

const document = {
  getElementById(id) { if (!cache.has(id)) cache.set(id, proxyEl(id)); return cache.get(id); },
  querySelector(sel) { if (!cache.has(sel)) cache.set(sel, proxyEl(sel)); return cache.get(sel); },
  querySelectorAll() { return []; },
  createElement(tag) { return proxyEl('created:' + tag); },
  addEventListener() {},
  body: proxyEl('body'), documentElement: proxyEl('html'), title: ''
};

const store = new Map();
const storage = {
  getItem: k => store.has(k) ? store.get(k) : null,
  setItem: (k, v) => store.set(k, String(v)),
  removeItem: k => store.delete(k),
  clear: () => store.clear()
};

const chain = new Proxy(function () {}, {
  get: () => chain,
  apply: () => chain
});
const leaflet = new Proxy({}, { get: () => chain });

const ctx = {
  console, document, localStorage: storage, sessionStorage: storage,
  location: { hash: '', href: 'http://localhost/index_kz.html', pathname: '/index_kz.html' },
  fetch: () => Promise.reject(new Error('no net in smoke')),
  setTimeout: () => 0, clearTimeout: () => {}, setInterval: () => 0, clearInterval: () => {},
  requestAnimationFrame: () => 0,
  addEventListener() {}, removeEventListener() {}, dispatchEvent() { return true; },
  ResizeObserver: class { observe() {} disconnect() {} },
  IntersectionObserver: class { observe() {} disconnect() {} },
  matchMedia: () => ({ matches: false, addEventListener() {} }),
  L: leaflet,
  navigator: { userAgent: 'smoke' },
  Date, Math, JSON, URL, encodeURIComponent, decodeURIComponent, TextEncoder, TextDecoder
};
ctx.window = ctx;
ctx.globalThis = ctx;
vm.createContext(ctx);

const files = [
  'js/kz/tech-types.js', 'js/kz/text-match.js', 'js/kz/sort.js',
  'js/kz/favorites.js', 'js/kz/data.js', 'js/kz/tenders-data.js',
  'js/kz/tenders.js', 'js/kz/app.js', 'js/kz/print.js'
];
for (const f of files) {
  try {
    vm.runInContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), ctx, { filename: f });
    console.log('ok  ', f);
  } catch (e) {
    console.error('FAIL', f, e && e.stack || e);
    process.exitCode = 1;
  }
}
console.log('EnergoUI:', !!ctx.EnergoUI, 'EnergoRegistry:', !!ctx.EnergoRegistry,
  'EnergoTenders:', !!ctx.EnergoTenders, 'items:', (ctx.KZ_REGISTRY || {}).items?.length);

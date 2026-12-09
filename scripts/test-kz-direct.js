#!/usr/bin/env node
/* Офлайн-тесты казахстанских прямых адаптеров на сохранённых фикстурах. */
'use strict';
const fs = require('fs');
const path = require('path');
const assert = require('assert');

const ROOT = path.join(__dirname, '..');
const fixture = (f) => fs.readFileSync(path.join(ROOT, 'prototype', 'fixtures', f), 'utf8');

const { parseList, parseBlock, NAME } = require('./sources/kz/mp-direct.js');
const { planDate } = require('./sources/kz/samruk-direct.js');
let passed = 0;
function test(name, fn) {
  try { fn(); console.log('ok   ' + name); passed++; }
  catch (e) { console.error('FAIL ' + name + ': ' + (e && e.message)); process.exitCode = 1; }
}

test('MP: имя адаптера и фикстура на месте', () => {
  assert.equal(NAME, 'mp-direct');
  assert.ok(fixture('mp-tenders.html').includes('list-lot__link'));
});

test('MP: список разбирается на записи с БИН заказчика', () => {
  const rows = parseList(fixture('mp-tenders.html'));
  assert.ok(rows.length >= 3, 'rows=' + rows.length);
  const qamqor = rows.find(r => r.customer.includes('Қамқор Локомотив'));
  assert.ok(qamqor, 'нет записи Қамқор Локомотив');
  assert.equal(qamqor.customerInn, '030440000940');
  assert.ok(/^MP:\d+$/.test(qamqor.id), 'id=' + qamqor.id);
  assert.ok(qamqor.url.startsWith('https://mp.kz/tender/'), 'url=' + qamqor.url);
  assert.ok(qamqor.title.length > 3);
});

test('MP: цена и даты разбираются', () => {
  const rows = parseList(fixture('mp-tenders.html'));
  const withPrice = rows.find(r => r.priceNum > 0);
  assert.ok(withPrice && withPrice.priceNum > 0);
  assert.ok(/^\d{4}-\d{2}-\d{2}/.test(withPrice.deadline), 'deadline=' + withPrice.deadline);
});

test('Samruk: planDate переводит durationMonth в дату месяца', () => {
  assert.equal(planDate('11.2026'), '2026-11-01');
  assert.equal(planDate(''), '');
  assert.equal(planDate('некорректно'), '');
});

test('Samruk: фикстура plan-items содержит заказчиков и суммы', () => {
  const rows = JSON.parse(fixture('samruk-plan-items.json'));
  assert.ok(Array.isArray(rows) && rows.length > 0);
  const shulba = rows.find(r => String(r.client || '').includes('Шульбинская'));
  assert.ok(shulba, 'нет записи Шульбинской ГЭС');
  assert.ok(Number(shulba.sumTruNoNds) > 0);
});

if (!process.exitCode) console.log('\nТесты казахстанских прямых адаптеров пройдены: ' + passed);

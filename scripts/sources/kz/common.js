#!/usr/bin/env node
/* Общие функции казахстанских источников: запись, цена, фаза, сопоставление. */
'use strict';

const path = require('path');
const TM = require(path.join(__dirname, '..', '..', '..', 'js', 'kz', 'text-match.js'));

function today() { return new Date().toLocaleDateString('ru-RU', { timeZone: 'Europe/Moscow' }); }

function fmtKzt(n) {
  const num = Number(n || 0);
  return num.toLocaleString('ru-RU', { maximumFractionDigits: 2 }) + ' ₸';
}

function isoDate(value) {
  const m = /^(\d{4}-\d{2}-\d{2})/.test(String(value || ''));
  if (m) return String(value).slice(0, 10);
  const d = Date.parse(value);
  return Number.isNaN(d) ? '' : new Date(d).toISOString().slice(0, 10);
}

function phaseOf(status, deadlineIso) {
  const s = String(status || '').toLowerCase();
  if (/несостоявш|состоявшийся|заверш|отмен|исполн|archive/.test(s)) return 'archive';
  if (deadlineIso) {
    const now = new Date().toISOString().slice(0, 10);
    if (deadlineIso < now) return 'archive';
  }
  return 'active';
}

/* Каноническая запись tenders.json для KZ. */
function makeRecord(o) {
  const matched = (o.matched || []);
  const rec = {
    id: o.id, regNumber: o.regNumber || o.id, externalId: o.id,
    title: String(o.title || '').replace(/\s+/g, ' ').trim(),
    customer: String(o.customer || '').replace(/\s+/g, ' ').trim(),
    customerInn: String(o.customerInn || ''), customerCode: String(o.customerInn || ''),
    matchedOrgId: '', matchedOrgName: '',
    platformCode: o.platformCode, platformName: o.platformName, platformUrl: o.platformUrl,
    source: o.source, sourceName: o.sourceName, law: o.law,
    price: o.priceNum ? fmtKzt(o.priceNum) : '',
    priceNum: Number(o.priceNum || 0),
    published: isoDate(o.published), deadline: isoDate(o.deadline), updated: isoDate(o.published),
    status: String(o.status || ''), stage: 1, phase: phaseOf(o.status, o.deadline),
    url: o.url,
    keywords: matched, matchedKeywords: matched, enterpriseIds: [],
    foundAt: new Date().toISOString(), lastSeen: new Date().toISOString(),
    sources: [{
      source: o.source, sourceName: o.sourceName, platformCode: o.platformCode,
      platformName: o.platformName, url: o.url
    }],
    isNew: false
  };
  return rec;
}

/* Сопоставление с реестром KZ: по БИН (если он есть в enterprises) и по названию. */
function matchEnterprise(rec, enterprises) {
  const list = (enterprises && enterprises.items) || [];
  const text = (rec.title + ' ' + rec.customer).toLowerCase();
  for (const e of list) {
    if (rec.customerInn && e.bin && String(e.bin) === rec.customerInn) {
      rec.matchedOrgId = e.id; rec.matchedOrgName = e.name; rec.enterpriseIds = [e.id];
      return;
    }
  }
  for (const e of list) {
    const names = [e.name, e.query, ...(e.aliases || [])].filter(Boolean).map(x => String(x).toLowerCase());
    if (names.some(n => n.length > 3 && text.includes(n))) {
      rec.matchedOrgId = e.id; rec.matchedOrgName = e.name; rec.enterpriseIds = [e.id];
      return;
    }
  }
}

/* Оставляем только записи, прошедшие фильтр ключевых слов (requireKeyword). */
function keywordFilter(records, keywords, requireKeyword) {
  if (!requireKeyword) return records;
  return records.filter(r => (r.matchedKeywords || []).length > 0);
}

module.exports = { today, fmtKzt, isoDate, phaseOf, makeRecord, matchEnterprise, keywordFilter, TM };

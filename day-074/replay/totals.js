'use strict';

const { scale, scenarios } = require('./weekly');
const { validate } = require('./catalog');

// Every part reports contributions per dollar of opening equity. Convert
// to dollars at the time of the cash flow before summing across weeks.
function account(parts, scenario) {
  if (!parts.length || !Object.hasOwn(scenarios, scenario)) throw Error('Missing account history');
  let equity = 1, gold = 0, silver = 0, fees = 0, carry = 0, fills = 0;
  let floor = 0, worst = null, sessions = 0;
  for (const part of parts) {
    const r = part[scenario];
    const unit = equity / scale;
    gold += unit * r.gold;
    silver += unit * r.silver;
    fees += unit * r.fees;
    carry += unit * r.carry;
    fills += r.fills;
    sessions += part.n;
    floor = Math.min(floor, r.floor / scale);
    if (!worst || r.net < worst.net)
      worst = { first: part.first, last: part.last, net: r.net };
    equity *= 1 + r.net / scale;
  }
  const residual = (equity - 1) - (gold + silver - fees - carry);
  const round = x => Number(x.toFixed(8)) || 0;
  return {
    sessions, fills, segments: parts.length, growth: round(equity - 1),
    gold: round(gold), silver: round(silver), fees: round(fees), carry: round(carry),
    roundingResidual: round(residual), maxDrawdown: floor,
    worstSegment: { first: worst.first, last: worst.last, growth: worst.net / scale }
  };
}

function summarizeCatalog(rows) {
  const counts = validate(rows);
  const accounts = {};
  for (const period of Object.keys(counts)) {
    const parts = rows.flatMap(row => row.parts).filter(part => part.period === period);
    accounts[period] = Object.fromEntries(
      Object.keys(scenarios).map(model => [model, account(parts, model)]));
  }
  return accounts;
}

module.exports = { account, summarizeCatalog };

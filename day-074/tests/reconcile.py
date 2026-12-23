"""Verify CLI outputs independently with Python's standard library."""
from pathlib import Path
from datetime import date
from math import isclose, prod, exp, log as logarithm
import csv
import json


def read(name):
    with Path(name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def check(actual, expected):
    if not isclose(float(actual), expected, rel_tol=1e-8, abs_tol=1e-9):
        raise AssertionError((actual,expected))


def verify(log, bars):
    # Rebuild USD positions from the trade blotter alone. Never rely on saved P&L.
    position=[0.,0.]
    equity=1.
    peak=1.
    max_dd=0.
    prev=None
    for r in log:
        t=date.fromisoformat(r['date'])
        q=bars[t]
        if prev is not None:
            prices=bars[prev]
            changes=[(p/p0-1)*d for d,p,p0 in zip(position,q,prices)]
            carry=sum(abs(v)*(.05 if v>=0 else .02) for v in position)*(t-prev).days/365
            for metal, change in zip(('gold','silver'),changes):
                check(r[metal+'_pnl'],change)
            check(r['financing'],carry)
            equity+=sum(changes)-carry
            position=[v+x for v,x in zip(position,changes)]
        trades=[float(r['gold_trade']),float(r['silver_trade'])]
        fee=abs(trades[0])*.0003+abs(trades[1])*.0006
        check(r['execution_cost'],fee)
        equity-=fee
        position=[v+x for v,x in zip(position,trades)]
        check(r['equity'],equity)
        for i,key in enumerate(['gold_weight','silver_weight']):
            check(r[key],position[i]/equity)
        peak=max(equity,peak)
        max_dd=min(max_dd,equity/peak-1)
        prev=t
    for v in position:
        check(v,0.)
    duration=(prev-date.fromisoformat(log[0]['date'])).days/365.25
    return equity**(1/duration)-1,max_dd


def main():
    results=json.loads(Path('out/results.json').read_text())
    bars={date.fromisoformat(r['date']):[float(r['xauusd']),float(r['xagusd'])] for r in read('data/paired.csv')}
    for scope in ['both','gold','silver']:
        for suffix,kind in [('','trend'),('-control','matched')]:
            log=read('out/'+scope+suffix+'.csv')
            cagr,dd=verify(log,bars)
            check(results['daily'][scope][kind]['cagr'],cagr)
            check(results['daily'][scope][kind]['dd'],dd)
            print(scope,kind,len(log),f'CAGR {cagr:.3%} and drawdown {dd:.3%} verified')
    marks=read('data/asia.csv')
    ratios=[float(x['open08'])/float(x['open00']) for x in marks]
    g=exp(sum(map(logarithm,ratios))/len(ratios))
    b=2*(g-1)/(g+1)*1e4
    total=prod(v*(1-.0003)/(1+.0003) for v in ratios)
    s=results['intraday']['full']
    check(s['cumulative'],total-1)
    check(s['breakEven'],b)
    print(len(marks),'sessions verified. Break-even round trip',round(b,4),'bp')


if __name__=='__main__':
    main()

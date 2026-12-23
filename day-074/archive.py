"""Convert pinned community archives into a synchronized panel, with an audit."""
import argparse
import csv
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from math import isfinite
from urllib.request import urlopen, Request
from time import sleep

import pyarrow.parquet as pq

SNAPSHOTS = {
    'XAUUSD_Gold':'3b2c751e94a0bb45dd527554014d522bf3ebd7fd',
    'XAGUSD_Silver':'a4228cf84dc277d0d0fa2cb3926036f26a597643',
}
END = '2026-11-30'


def retrieve(target, url):
    if target.exists():
        return
    for attempt in range(3):
        try:
            req = Request(url, headers={'User-Agent': 'MetalsLab/1.0'})
            with urlopen(req, timeout=50) as response:
                body = response.read(4_000_001)
            if not body.startswith(b'PAR1') or len(body)>4_000_000 or not body.endswith(b'PAR1'):
                raise ValueError('Unexpected parquet response')
            target.write_bytes(body)
            return
        except OSError:
            if attempt == 2:
                raise
            sleep(1 + attempt)


def series(name, cache, audit):
    result = {}
    stats = {'files':[], 'weekend':0, 'after_cutoff':0, 'accepted':0}
    for y in (2000, 2010, 2020):
        file = f'OANDA_{name}_D_{y}-01-01_to_{y+9}-12-31.parquet'
        url = f'https://huggingface.co/datasets/bunqi/OANDA_{name}/resolve/{SNAPSHOTS[name]}/D/{file}'
        path = cache / file
        retrieve(path, url)
        table = pq.read_table(path, columns=['time','open','high','low','close'])
        stats['files'].append({'url':url,'rows':len(table),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
        for r in table.to_pylist():
            t = datetime.fromtimestamp(r.pop('time'),timezone.utc)
            day = (t + timedelta(days=1)).date()
            label = str(day)
            if label > END:
                stats['after_cutoff'] += 1
                continue
            if day.weekday() >= 5:
                stats['weekend'] += 1
                continue
            if t.hour not in (21,22) or t.minute or t.second or label in result:
                raise ValueError(f'Bad timestamp or duplicate in {name} at {t}')
            if not all(isfinite(v) and 0 < r['low'] <= v <= r['high'] for v in r.values()):
                raise ValueError(f'Invalid OHLC in {name} at {t}')
            result[label] = r['close']
    stats['accepted'] = len(result)
    audit[name] = stats
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path, default=Path('data/cache'))
    args = parser.parse_args()
    out = Path('data')
    out.mkdir(exist_ok=True)
    args.cache.mkdir(parents=True,exist_ok=True)
    audit = {}
    gold, silver = [series(n,args.cache,audit) for n in SNAPSHOTS]
    common = sorted(gold.keys() & silver.keys())
    audit.update(rows=len(common), first=common[0], last=common[-1],
                 unpaired=sorted(gold.keys() ^ silver.keys()))
    if common[-1] != END or len(common)<5000:
        raise ValueError('The study requires the complete pinned sample.')
    with (out/'paired.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['date','xauusd','xagusd'])
        writer.writerows((d,gold[d],silver[d]) for d in common)
    audit['panel_sha256']=hashlib.sha256((out/'paired.csv').read_bytes()).hexdigest()
    (out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf8')
    print('Paired',len(common),common[0],common[-1],'Unpaired',audit['unpaired'])


if __name__=='__main__':
    main()

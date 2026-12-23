"""Extract two fixed intraday marks per weekday from the same pinned gold feed."""
import argparse
import calendar
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from math import isfinite

import pyarrow.parquet as pq
from archive import SNAPSHOTS, retrieve


def month(year_month):
    year, m = year_month
    end = calendar.monthrange(year,m)[1]
    tag = f'{year}-{m:02}'
    return f'OANDA_XAUUSD_Gold_60_{tag}-01_to_{tag}-{end:02}.parquet'


def extract(path):
    records = {}
    for r in pq.read_table(path,columns=['time','open']).to_pylist():
        stamp=datetime.fromtimestamp(r['time'],timezone.utc)
        if stamp.minute or stamp.second or stamp.microsecond:
            raise ValueError(f'Unexpected timestamp in {path}')
        if stamp.weekday()>=5 or stamp.hour not in (0,8):
            continue
        price=r['open']
        key=(str(stamp.date()),stamp.hour)
        if not isfinite(price) or price<=0 or key in records:
            raise ValueError(f'Invalid mark {key}')
        records[key]=price
    return records


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path,default=Path('data/cache'))
    args=parser.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    Path('data').mkdir(exist_ok=True)
    months=[(y,m) for y in range(2015,2027) for m in range(1,13) if (y,m)<(2026,12)]
    def load(ym):
        name = month(ym)
        path = args.cache/name
        url = 'https://huggingface.co/datasets/bunqi/OANDA_XAUUSD_Gold/resolve/'+SNAPSHOTS['XAUUSD_Gold']+'/60/'+name
        retrieve(path,url)
        return extract(path)
    marks={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for part in pool.map(load,months):
            if marks.keys() & part.keys():
                raise ValueError('Overlapping data files')
            marks.update(part)
    days=sorted(set(d for d,h in marks))
    complete=[d for d in days if (d,0) in marks and (d,8) in marks]
    missing=sorted(set(days)-set(complete))
    with Path('data/asia.csv').open('w',encoding='utf8',newline='') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['date','open00','open08'])
        writer.writerows((d,marks[d,0],marks[d,8]) for d in complete)
    audit={'months':len(months),'complete':len(complete),'one_mark_only':missing,
           'no_quote_definition':'A weekday lacking both marks is outside the observed panel.'}
    Path('data/hours.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf8')
    print('Complete sessions', len(complete), 'One mark only', len(missing))


if __name__=='__main__':
    main()

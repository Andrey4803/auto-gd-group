from pathlib import Path
p1=Path('1.txt').read_text(encoding='utf-8')
p2=Path('2.txt').read_text(encoding='utf-8')
objs1=[o.strip() for o in p1.split(';') if o.strip()]
objs2=[o.strip() for o in p2.split(';') if o.strip()]
keys1=set()
keys2=set()
for o in objs1:
    parts=[p.strip() for p in o.split(',') if p.strip()]
    try:
        p=list(map(int,parts))
    except:
        continue
    if len(p)>3:
        keys1.add(p[3])
for o in objs2:
    parts=[p.strip() for p in o.split(',') if p.strip()]
    try:
        p=list(map(int,parts))
    except:
        continue
    if len(p)>3:
        keys2.add(p[3])
print('keys1 sample (first 10):',sorted(list(keys1))[:10])
print('keys2 sample (first 10):',sorted(list(keys2))[:10])
print('count keys1=',len(keys1),'keys2=',len(keys2))
print('intersection count=',len(keys1 & keys2))
print('intersection sample:', sorted(list(keys1 & keys2))[:20])

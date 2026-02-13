from pathlib import Path
p1=Path('1.txt').read_text(encoding='utf-8')
p2=Path('2.txt').read_text(encoding='utf-8')
objs1=[o.strip() for o in p1.split(';') if o.strip()]
objs2=[o.strip() for o in p2.split(';') if o.strip()]
lookup={}
for o in objs2:
    parts=[p.strip() for p in o.split(',') if p.strip()]
    try:
        params=list(map(int,parts))
    except:
        continue
    if len(params)>3:
        lookup[params[3]]=params

candidates_per_match=[]
matches_with_9999=[]
for o in objs1:
    parts=[p.strip() for p in o.split(',') if p.strip()]
    try:
        p1s=list(map(int,parts))
    except:
        continue
    # check if any value==9999
    has=False
    for i in range(0,len(p1s)-1,2):
        if p1s[i+1]==9999:
            has=True
            break
    if not has:
        continue
    key=p1s[3] if len(p1s)>3 else None
    if key in lookup:
        p2=lookup[key]
        ids=set()
        for j in range(0,len(p2)-1,2):
            ids.add(p2[j])
        candidates_per_match.append(ids)
        matches_with_9999.append((key,p1s,p2))

print('Matches with 9999 count=',len(matches_with_9999))
if not matches_with_9999:
    raise SystemExit(0)
# compute intersection
intersect=set.intersection(*candidates_per_match)
print('Intersection of ids across matched objects:',intersect)
# compute frequency of ids
from collections import Counter
cnt=Counter()
for ids in candidates_per_match:
    for id in ids:
        cnt[id]+=1
print('Top candidate ids and counts (id:count):')
for id,count in cnt.most_common(20):
    print(id,':',count)
# show sample matched pairs
print('\nSample matched objects (first 3):')
for key,p1s,p2 in matches_with_9999[:3]:
    print('key=',key)
    print('p1 (first 12):',p1s[:12])
    print('p2 (first 18):',p2[:18])
    print()

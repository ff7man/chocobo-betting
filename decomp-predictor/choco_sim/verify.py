"""Simulate every recorded PSX race and compare with the real finish.
Seed = recorded frame + load offset (68..72). The offset is chosen by matching the six
starting top speeds only, so the race result never influences it."""
import csv,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
def sim(inp):
    out=subprocess.run(['choco_sim/race'],input=''.join(inp),capture_output=True,text=True,check=True).stdout.split('\n')
    return [[tuple(map(int,x.split(','))) for x in l.split()] for l in out if l]
def par(lines):
    n=max(1,len(lines)//8+1)
    with ThreadPoolExecutor(8) as ex: return [r for part in ex.map(sim,[lines[i:i+n] for i in range(0,len(lines),n)]) for r in part]
top=lambda x:{i for i,(a,p) in enumerate(x) if p in(1,2)}
tot=collections.Counter()
for cls,name in enumerate('cbas'):
    races=collections.OrderedDict()
    for r in csv.DictReader(open(f'../ml/rank{name}.csv',newline='')):
        if r['raceid']!='raceid': races.setdefault((r['raceid'],r['frame'],r['random']),[]).append(r)
    all_=list(races.items()); items=[(k,v) for k,v in all_ if len(v)==6][2:]   # race.lua: discard first two
    todo=list(range(len(items))); got={}; offs=collections.Counter()
    for off in (70,69,68,71,72):
        res=par([f"{int(items[i][0][1])+off} {cls} {int(name!='c' and items[i][0][2]=='0')} {int(cls>=2)}\n" for i in todo])
        left=[]
        for i,s in zip(todo,res):
            if [a for a,b in s]==[int(r['ts']) for r in items[i][1]]: got[i]=s; offs[off]+=1
            else: left.append(i)
        todo=left
    order=bet=0
    for i,s in got.items():
        real=[(int(r['ts']),int(r['winorder'],16)) for r in items[i][1]]
        order+=s==real; bet+=top(s)==top(real)
    n=len(items); tot.update(n=n,order=order,bet=bet)
    print(f"class {name.upper()}: races {n}, setup matched {len(got)}, full order {order} ({100*order/n:.3f}%), winning bet {bet} ({100*bet/n:.3f}%), offsets {dict(offs)}",flush=True)
print('TOTAL',dict(tot))

"""Writes the texts still unread (townspeople's talk, events, festivals) after typos.py's corrections, to files for reading."""
import sys,os; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from lines import *
import romance,typos
out=sys.argv[1]; seen=set()
def dump(name,g,ids):
    n=0
    with open(f'{out}/{name}.txt','w') as f:
        for s in ids:
            L=[]
            for k,t in enumerate(texts(g,s)):
                t=typos.text(g,s,k,t)
                if t in seen or len(t)<4: continue
                seen.add(t); L.append(f'{k} {flat(t)}')
            if L: f.write(f'=== {g[0]}{s}\n'+'\n'.join(L)+'\n')
    print(name,os.path.getsize(f'{out}/{name}.txt'))
done={992,993,996,998,1008,1011,1014,1018,1025,1026}
for s in [*done,*range(16,80)]: seen|={typos.text('fomt',s,k,t) for k,t in enumerate(texts('fomt',s))}
for s in (1061,1062,1065,1067,1078,1081,1084,1088,1095,1096,*range(16,75)): seen|={typos.text('mfomt',s,k,t) for k,t in enumerate(texts('mfomt',s))}
dump('talk','fomt',[s for s in range(985,1031) if s not in done])
dump('ev1','fomt',[*range(1,16),*range(80,600)]); dump('ev2','fomt',range(600,985)); dump('ev3','fomt',range(1061,1328))
hers=sorted({m for f,m in romance.M['overlay']+romance.EXITS}|set(romance.NEW))
dump('hers','mfomt',hers)

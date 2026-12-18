import sys; sys.path[:0]=['/var/home/Seth/Projects/fomt-plus/mod','/var/home/Seth/Projects/fomt-plus/analysis']
import translate as T,girl_text
from trans import *
import re,struct
def defs(name):
    o={}
    for l in open(f'fomt/data/item/{name}.def',encoding='latin-1').read().splitlines():
        m=re.match(r'/\*\s*([0-9A-Fa-f]+)\s*\*/\s*o\(\s*(\w+),',l)
        if m:o[m[2]]=int(m[1],16)
    return o
tag=defs('article'); A={i:i for i in range(59)}
A|={63+n:tag[f'ALBUM_{n}'] for n in range(1,11)}
A|={b:tag[a] for a,b in dict(PERFUME=86,INVITATION=89,DRESS=90,FACIAL_PACK=91,SKIN_LOTION=92,SUNBLOCK=93,LUMBER=94,GOLDEN_LUMBER=95,ANIMAL_FODDER=96,CHICKEN_FEED=97).items()}
M_={int(f):m for f,m in json.load(open('analysis/align.json')).items()}
for f in range(1,1329):
    if f not in M_: M_[f]=f+M_[max(x for x in M_ if x<f)]-max(x for x in M_ if x<f)
SM={m:f for f,m in M_.items()}
SLOTS=[*range(16,80),14,15,80,81,82,83,84,88]
for a,b in zip(range(16,88),SLOTS): SM[a]=b
NPC=[*range(992,999),*range(1006,1028)]; DOOR=[108,272,358,370,371,372,373,374,375,376,378,519,523,526,528,983]
if __name__=='__main__':
    d=open('roms/mfomt.gba','rb').read(); gaps=collections.defaultdict(lambda:collections.defaultdict(set))
    for mid in [*range(16,88),*[M_[f] for f in NPC+DOOR]]:
        o=struct.unpack_from('<I',d,0x1014BC+4*mid)[0]-0x8000000
        maps=dict(flag=lambda v:VM.get(v),anim=lambda v:AN.get(v),article=lambda v:A.get(v),script=lambda v:SM.get(v))
        c=girl_text.chunks(d,o)
        if b'CODE' in dict(c): T.translate(c,maps,lambda k,v:gaps[k][v].add(mid))
    for k in gaps: print(k,len(gaps[k]),{v:sorted(s)[:5] for v,s in sorted(gaps[k].items(),key=str)})

from selct import *
import selct
from romsel import rel
V2.update({414:384,440:396,168:160,171:163,309:301,312:304,325:317,328:320,459:415,469:425}); V2.update({512+k:456+k for k in range(5)})
EXC={102,106,157,202,342,349,350,356,403,409,410,411,492,493,527,532,540,571,572,308,316,379,717,976,977,982,991,994,997,1031,1042,1048,1060,1129,1163,467,797,798,819,810,811,812,*range(465,490),*range(822,868),*range(1006,1011),1012,1013,*range(1015,1018),*range(1019,1025),1027,1028}-{1008}
PICK=[]
for line in open('analysis/shots/select.txt').read().split('\n')[2:]:
    p=line.split(' ',4)
    if len(p)<4: continue
    f,m,x,y=map(int,p[:4])
    if f in EXC or max(x,y)<9: continue
    if rel(FF,f,0) or rel(MM,m,1) or 589<=f<=688: PICK.append((f,m))
if __name__=='__main__':
    print(len(PICK))
    z=collections.defaultdict(set)
    for f,m in PICK+[(None,x) for x in [*range(16,88),1384,1386,1388,1391,1153,1154,1155,1156,1157]]:
        r,g_=tr(m)
        for k,v in g_.items():
            for x in v: z[k,x].add(m)
    for (k,x),s in sorted(z.items(),key=str):
        ctx=[]
        if k=='flag':
            for m in s:
                if m in MM:
                    for l in MM[m][1].split('\n'):
                        if re.search(rf'Func03E\({x}\) == 0',l) and not re.search(r'Func03E\(\d+\) == 2 &&|== 2 && Func03E',l): ctx.append((m,l.strip()[:90]))
        print(k,x,sorted(s)[:6],ctx[:2])


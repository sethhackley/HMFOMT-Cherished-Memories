from gaps import *
repl=set(NPC+DOOR)|set(range(16,80)); use=collections.defaultdict(set)
for n,v in F.items():
    for x in re.findall(r'(?:Func03E|Proc03F)\((\d+)',v[1]): use[int(x)].add(n)
f=VD['fomt']; fl=lambda i:f[i][0]=='flag' and f[i][1]>=0x2140
bits=collections.Counter()
for i in range(590):
    if f[i][0]=='flag':
        for b in range(f[i][3]): bits[f[i][1]*8+f[i][2]+b]+=1
mapped=set(VM.values())
pool=[i for i in range(60,590) if fl(i) and use[i]<=repl and i not in(568,569,570,571) and all(bits[f[i][1]*8+f[i][2]+b]==1 for b in range(f[i][3]))]
if __name__=='__main__':
    free=[i for i in pool if i not in mapped]
    print('pool',len(pool),'not also a target',len(free),'widths',collections.Counter(f[i][3] for i in free)); print(free)
    print('F const vars',[i for i in range(590) if f[i][0]=='const'],[f[i] for i in range(590) if f[i][0]=='const'])
    m=VD['mfomt']; print('M widths wide',[(i,m[i][1:]) for i in range(60,728) if m[i][0]=='flag' and m[i][3]>2][:20])

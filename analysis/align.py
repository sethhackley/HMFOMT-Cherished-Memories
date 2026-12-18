import re,glob,os,difflib,json
R='/var/home/Seth/Projects/fomt-plus/analysis/scripts/'
def load(g):
    o={}
    for f in glob.glob(R+g+'/*.mary'):
        t=open(f,errors='surrogateescape').read(); n=int(os.path.basename(f)[:4])
        msgs=re.findall(r'const (MESSAGE_\d+) = "((?:[^"\\]|\\.)*)"',t)
        body=t[t.index('{'):] if '{' in t else t
        code=re.sub(r'\s+const .*','',body)
        o[n]=(dict(msgs),code)
    return o
F,M=load('fomt'),load('mfomt')
norm=lambda s:re.sub(r'\W+',' ',re.sub(r'\\x05|\\x0C|\\r|\\n',' ',s)).strip().lower()
if __name__=='__main__':
    print(len(F),len(M),max(F),max(M)); nm=sum(len(v[0]) for v in F.values()); print('messages',nm,sum(len(v[0]) for v in M.values()))
    allm={norm(x) for v in M.values() for x in v[0].values()}
    print('F messages found somewhere in M:',sum(norm(x) in allm for v in F.values() for x in v[0].values()))
    same=[n for n in F if n in M and F[n][1]==M[n][1]]; print('same id & code',len(same))
    # best M script for each F by shared messages
    inv={}
    for n,v in M.items():
        for x in v[0].values(): inv.setdefault(norm(x),set()).add(n)
    best={}
    for n,v in F.items():
        c={}
        for x in v[0].values():
            for k in inv.get(norm(x),()): c[k]=c.get(k,0)+1/len(inv[norm(x)])
        if c: best[n]=max(c,key=c.get)
    for lo in range(0,1328,40):
        print(lo,[(n,best.get(n)) for n in range(lo,min(lo+40,1328),8)])
    json.dump(best,open(R+'../align.json','w'))

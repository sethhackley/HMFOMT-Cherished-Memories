import difflib
from selct import *
from romsel import rel
V2.update({414:384,440:396,168:160,171:163,309:301,312:304,325:317,328:320,459:415,469:425}); V2.update({512+k:456+k for k in range(5)})
def src(D,n,mf):
    t=D[n][1]
    if mf:
        t=re.sub(r'(Func03E|Proc03F)\((\d+)',lambda m:f'{m[1]}({V2.get(int(m[2]),"M"+m[2])}',t)
        t=re.sub(r'(SetEntityAnim\(\d+, )(\d+)',lambda m:m[1]+str(AN.get(int(m[2]),'M'+m[2])),t)
        t=re.sub(r'Proc038\((\d+)\)',lambda m:'Proc038(%s)'%(SM.get(int(m[1]),'M'+m[1]) if int(m[1])>87 else 'M'+m[1]),t)
    t=re.sub(r'const MESSAGE.*','',t)
    return [l.strip() for l in t.split('\n') if l.strip() not in('','{','}') and not l.strip().startswith('#') and not l.strip().startswith('script ') and l.count(' == 1')<12]
lo,hi=int(sys.argv[1]),int(sys.argv[2])
for f,m in sorted(M_.items()):
    if not lo<=f<hi or f not in FF or m not in MM or not(rel(FF,f,0) or rel(MM,m,1)): continue
    d=[l for l in difflib.unified_diff(src(FF,f,0),src(MM,m,1),lineterm='',n=0)][2:]
    d=[l for l in d if l[0]!='@']
    if d: print(f'## {f} {m} ({len(d)})',' ~ '.join(l[:int(sys.argv[3])] for l in d[:int(sys.argv[4])]))

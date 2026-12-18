import sys,difflib
from selct import *
def src(D,n,mf):
    t=D[n][1]
    if mf:
        t=re.sub(r'(Func03E|Proc03F)\((\d+)',lambda m:f'{m[1]}({V2.get(int(m[2]),"M"+m[2])}',t)
        t=re.sub(r'(SetEntityAnim\(\d+, )(\d+)',lambda m:m[1]+str(AN.get(int(m[2]),'M'+m[2])),t)
        t=re.sub(r'Proc038\((\d+)\)',lambda m:'Proc038(%s)'%(SM.get(int(m[1]),'M'+m[1]) if int(m[1])>87 else 'M'+m[1]),t)
    return [l for l in t.split('\n') if l.strip()]
for f in map(int,sys.argv[1:]):
    print('=====',f,M_[f])
    for l in difflib.unified_diff(src(FF,f,0),src(MM,M_[f],1),lineterm='',n=0): print(l[:200])

from where_kai import *
def d(b,tag): return run(tag,sav('Kai','wed'),b,['left:4','10'],['200'])
a=d('Proc037(1)\n','pf')
for f in range(195,200):
    b=d(f'Proc03F({f}, 2)\nProc037(1)\n','pf'); print('>>',f,[(hex(i),a[i],b[i]) for i in range(len(a)) if a[i]!=b[i]][:40], d1[P-16:P].hex() if 0 else '')

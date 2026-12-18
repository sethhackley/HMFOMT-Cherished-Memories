# every switch over a given article: which group holds Stones (49) and which the unused 40
import re,glob
n=0
for f in sorted(glob.glob('analysis/scripts/fomt/*.mary')):
    t=open(f,encoding='latin-1').read()
    for m in re.finditer(r'( *)switch Func044\(\)\n\1\{(.*?)\n\1\}',t,re.S):
        cs=re.findall(r'case ([\d, ]+)\n\s*\{\s*([^\n]*)',m[2]); n+=1
        g=lambda i:next(((len(c.split(',')),b) for c,b in cs if str(i) in c.replace(' ','').split(',')),None)
        a,b=g(40),g(49)
        print(f[-9:-5],40,a,49,b)
print(n)

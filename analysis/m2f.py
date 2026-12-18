import pickle,collections,re,sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from maps import *
V=pickle.load(open(R+'../maps.pkl','rb'))
ENT={('Proc02D',0),('SetEntityAnim',0),('SetEntityFacing',0),('SetEntityPosition',0),('Proc083',0),('Proc00C',0),('Proc080',0),('GetEntityFacing',0),('Proc00A',0),('GetEntityLocation',0),('Proc011',0),('Func086',0),('Proc008',0),('Func07F',0),('Proc00F',0),('Func085',0),('Func084',0),('Proc08D',0),('GetEntityX',0),('GetEntityY',0)}
CAT={'ent':ENT,'anim':{('SetEntityAnim',1)},'var':{('Func03E',0),('Proc03F',0)},'script':{('Proc038',0)},'face':{('Proc030',0)},'loc':{('Proc016',0),('cmp','GetEntityLocation')}}
def cat(name):
    o=collections.defaultdict(collections.Counter)
    for k in CAT[name]:
        for a,c in V.get(k,{}).items():
            for b,n in c.items(): o[a][b]+=n
    return {a:c.most_common(2) for a,c in o.items()}
if __name__=='__main__':
    for n in CAT:
        m=cat(n); print('==',n,len(m),'vals; weak:',[(a,c) for a,c in sorted(m.items()) if len(c)>1 and c[0][1]<3*c[1][1]][:25])
        # run-length offsets
        last=None; s=[]
        for a in sorted(m):
            d=m[a][0][0]-a
            if d!=last: s.append(f'{a}:{d:+d}'); last=d
        print('  offsets',' '.join(s[:140]))

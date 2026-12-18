"""Two pairs of test saves for her family (husband: Kai), each slot the evening before something happens:
baby-test 1: the announcement, 2: the birth; child-test 1: the fall from the bed, 2: the first steps. Both children are called Lily."""
import sys; sys.argv=['x','Rick']
from family import *
L2='600 start 120 start 120 a 120 a 480'.split()
name=f'poke={P+0x18:x}:'+b'Lily\0\0\0\0'.hex()
# people only move while the clock runs, so step outside for a moment after changing it
OUTSIDE='down:60 10 left:26 10 down:40 200 left:10 down:60 250 300 b 60 up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
def make(src,pre,slot,out):
    tag='V'+out+str(slot); r=R+f'build/tmp-{tag}.gba'; rom(tag,{}); f=A+f'saves/{tag}.sav'
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    play(r,tag,L2+pre+[H(19),'60']+OUTSIDE+['start','150','a','150','a','120']+(['right','40'] if slot==2 else [])+'a 200 shot a 200 shot b 60 b 100 shot'.split()+['dumpsav='+f],src); os.remove(r); return f
def pair(name,one,two):
    f1=make(*one,1,name); f2=make(*two,2,name); a,b,s1,s2=(bytearray(open(x,'rb').read()) for x in (f1,f2,one[0],two[0]))
    d1=[i for i in range(len(a)) if a[i]!=s1[i]]; d2=[i for i in range(len(b)) if b[i]!=s2[i]]; print('>>',name,'slot 1',hex(min(d1)),hex(max(d1)),'slot 2',hex(min(d2)),hex(max(d2)))
    return a,b,d1,d2
if __name__=='__main__':
    love=f'poke={P+REC["Kai"]+20:x}:ffff'
    res={'baby':pair('baby',(sav('Kai','wed'),[day(1,2,15),love]),(sav('Kai','preg'),[day(2,0,15),f'poke={G+0x2144:x}:3b'])),
         'child':pair('child',(sav('Kai','birth'),[day(2,1,18),f'poke={P+0x29:x}:3b',name]),(sav('Kai','crawl'),[day(2,2,15),f'poke={P+0x29:x}:77',name]))}
    for k,(a,b,d1,d2) in res.items():
        print('>> first differing small offsets',[hex(i) for i in d1[:6]],[hex(i) for i in d2[:6]], 'between', [hex(i) for i in d1 if i>=min(d2)][:4])
        cut=min(i for i in d2 if i>max(d1)) if max(d1)<max(d2) else None; print('>>',k,'cut',cut and hex(cut))
    for k,(a,b,d1,d2) in res.items():
        o=bytes(b[:0x28])+bytes(a[0x28:0x4000])+bytes(b[0x4000:]); open(R+f'build/{k}-test.sav','wb').write(o); shutil.copy(R+'build/fomt-plus.gba',R+f'build/{k}-test.gba')

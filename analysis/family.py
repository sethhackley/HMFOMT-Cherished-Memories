"""The girl's family, stage by stage, each from a real save: family.py NAME STAGE. Stages: wed, preg, birth, crawl, walk, talk.
wed: the wedding on a clean save; the others change the date or the counter, sleep, and film the morning."""
import sys
if __name__=='__main__': n,stage=sys.argv[1:3]
sys.argv=['x','Rick']
from flow import *
import glob,shutil
A=R+'analysis/'; B=A+'saves/bachelors_test.sav'; DONE={'Rick':80,'Kai':90,'Cliff':100,'Gray':109,'Doctor':119}; W={'Rick':30,'Kai':39,'Cliff':47,'Gray':58,'Doctor':73}
t=[int(p[-9:-5]) for p in glob.glob(A+'scripts/fomt/*.mary') if '"Table' in open(p,encoding='latin-1').read()]
ST=['wed','preg','birth','crawl','walk']; sav=lambda n,s:A+f'saves/fam_{n}_{s}.sav'
wdate=lambda y,s,d:f'poke={P+0x2c:x}:{y:02x}{s|(d-1)<<2:02x}'
SLEEP='Proc034(2, 1)\nProc05C(50, -5)\nProc038(988)\n'
def run(tag,src,s,pre,steps,out=None):
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    r=R+f'build/tmp-{tag}.gba'; rom(tag,{i:s for i in t}); f=A+tag+'.bin'
    play(r,tag,L+pre+['a','400']+steps+([f'dumpsav={out}'] if out else [])+['mem=2000000:'+f],src)
    d=open(f,'rb').read(); os.remove(f); os.remove(r); return d
def show(n,stage,d): print('>>',n,stage,'date',d[G+16:G+19].hex(),'count',d[P+REC[n]+22]&7,'family',d[P:P+0x30].hex())
SAVE_='b 150 b 150 b 150 shot start 150 shot a 150 shot a 120 shot a 200 shot a 200 shot b 60 b 100'.split()
if __name__=='__main__':
    tag='W'+n+stage+'_'
    if stage=='wed':
        d=run(tag,B,f'if Func03E({F[DONE[n]]}) != 2\n{{\nProc034(1, 1)\nProc038({romance.SCRIPT[W[n]]})\n}}\n',[day(1,1,12),H(9),f'poke={P+REC[n]+20:x}:ffff',wdate(1,1,12),f'poke={G+0x1C34:x}:0000'],('a 160 '*6+'shot ').split()*7+'a 200 a 200 a 200 a 200 shot a 300 a 300 shot a 300 shot a 600 shot a 200 shot'.split()+SAVE_+['shot'],sav(n,'wed'))
    if stage=='preg':     # 33 days after the wedding, he loves her enough
        d=run(tag,sav(n,'wed'),SLEEP,[day(1,2,15),H(20),f'poke={P+REC[n]+20:x}:ffff','left:4','10'],['300']+'a 150 shot'.split()*22+['300']+SAVE_+['shot'],sav(n,'preg'))
    if stage=='birth':    # 59 days later
        d=run(tag,sav(n,'preg'),SLEEP,[day(2,0,16),H(20),f'poke={G+0x2144:x}:3a'],['300']+'a 150 '.split()*8+'a 150 shot'.split()*32+'start 60 a 200 shot'.split()+'a 200 shot'.split()*6+'b 900 shot b 200 shot b 200 shot'.split()+SAVE_+['shot'],sav(n,'birth'))
    if stage=='crawl':    # the child is 60 days old
        d=run(tag,sav(n,'birth'),SLEEP,[day(2,2,17),H(20),f'poke={P+0x29:x}:3b'],['300']+'a 150 shot'.split()*28+['300']+SAVE_+['shot'],sav(n,'crawl'))
    if stage=='walk':     # 120
        d=run(tag,sav(n,'crawl'),SLEEP,[day(3,0,18),H(20),f'poke={P+0x29:x}:77'],['300']+'a 150 shot'.split()*28+['300']+SAVE_+['shot'],sav(n,'walk'))
    if stage=='count':
        d=run(tag,sav(n,'preg'),SLEEP,[],['600','shot'])
    print('counter',d[G+0x2144],'child',d[P+3]&2,'stage',d[P+0x28],'age',d[P+0x29])
    sheet(tag,f'{tag}.png',8); show(n,stage,d)

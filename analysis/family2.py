"""After the first steps: out of the door (clock back?), and Kai's line the next day. family2.py ROM"""
import sys; rom0=sys.argv[1]; sys.argv=['x','Rick']
from family import *
n='Kai'; s=SLEEP
base=['300']+'a 150 '.split()*14
def go(tag,steps):
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    global R0
    rom(tag,{i:s for i in t}) if rom0=='new' else None
    r=R+f'build/tmp-{tag}.gba'; f=A+tag+'.bin'
    play(r,tag,L+[day(3,0,18),H(20),f'poke={P+0x29:x}:77','a','400']+steps+['mem=2000000:'+f],sav(n,'crawl')); d=open(f,'rb').read(); os.remove(f); os.remove(r); return d
d=go('Z1_',base+'shot down:60 10 left:26 10 down:40 200 shot 300 shot 300 shot left:10 down:60 200 shot 300 shot'.split())
print('>> out: flag bits',d[0x216a+G]>>3&3,'clock',d[G+0x12:G+0x14].hex())
sheet('Z1_','kai.png',6)

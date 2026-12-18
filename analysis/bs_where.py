import sys; sys.argv=['x','Rick']
from flow import *
import glob
from PIL import Image
S=R+'analysis/saves/bachelors_test.sav'; L='600 start 120 start 120 a 120 a 480 left:40 down:40 left:30 left:30 left:30 up:40 up:40 up:40'.split()
I=(2,26,23,7,20)
rom('wh',{347:'const M = "\\xFF&\\x05"\nProc034(2, 1)\nProc0C8()\nProc016(5, 600, 504)\nSetEntityPosition(0, 600, 504, 0)\nProc035(2, 1)\nProc037(20)\nTalkOpen()\n'+''.join(f'Proc039(1, GetEntity{w}({i}))\nTalkMessage(M)\n' for i in I for w in ('Location','X','Y'))+'TalkClose()\n'})
hs=(9,11,12,14,16,18,20)
for k,h in enumerate(hs): play(R+'build/tmp-wh.gba',f'K{k}_',LOAD+married('none')+[f'poke={G+0x2175:x}:{d0[G+0x2175]&~16:02x}',f'poke={G+0x2176:x}:{d0[G+0x2176]&~4:02x}',f'poke={G+0x2181:x}:00',day(1,1,8),H(h)]+CLOCK+['150','shot']+'a 45 shot'.split()*14,FY)
o=Image.new('RGB',(15*64,len(hs)*44+160))
for k in range(len(hs)):
    for j,f in enumerate(sorted(glob.glob(R+f'analysis/shots/K{k}_*'))): o.paste(Image.open(f).convert('RGB').crop((0,104,40,124)).resize((60,30)),(j*64,k*44))
o.paste(Image.open(R+'analysis/shots/K0_00.png') if __import__('os').path.exists(R+'analysis/shots/K0_00.png') else Image.open(sorted(glob.glob(R+'analysis/shots/K0_*'))[0]),(0,len(hs)*44)); o.resize((1920,o.size[1]*2)).save(R+'analysis/shots/kai.png')

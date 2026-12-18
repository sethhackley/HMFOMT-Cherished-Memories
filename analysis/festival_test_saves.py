"""build/festival-test.sav: Data 1 the morning of the fireworks (Summer 24), Data 2 of the full moon (Fall 13, Moon Dumplings in the rucksack); married to the Goddess."""
import sys; sys.argv=['x','wed']
from goddess_save import *
T=R+'build/tmp-'; a,b=T+'f1.sav',T+'f2.sav'; w=s('walk'); name=f'poke={P+0x18:x}:'+b'Leo\0\0\0\0\0\0\0\0\0'.hex(); flags=[f'poke={P+0x28:x}:00'][:0]
new='Proc03F(414, 0)\nProc03F(415, 0)\nProc03F(424, 0)\nProc034(1, 1)\nProc035(1, 1)\n'
run('GT1_',w,new,[day(3,1,24),H(9),name],['300','shot']+SAVE_+['shot'],a)
run('GT2_',w,new+'if Func053(150) == -1\n{\nFunc059(150, 1)\n}\n',[day(3,2,13),H(9),name],['300','shot']+'b 150 start 150 a 150 a 120 right:3 60 a 200 shot a 200 shot b 60 b 100 shot'.split(),b)
x,y=open(a,'rb').read(),open(b,'rb').read(); open(R+'build/festival-test.sav','wb').write(y[:0x28]+x[0x28:0x4000]+y[0x4000:]); os.remove(a); os.remove(b)
for tag,k in (('GT3_','left:3 60'),('GT4_','')): play(R+'build/fomt-plus.gba',tag,('600 start 120 start 120 '+k+' shot a 120 a 480 shot left:4 10 a 200 shot').split(),R+'build/festival-test.sav')
sheet('GT','kai2.png',8)

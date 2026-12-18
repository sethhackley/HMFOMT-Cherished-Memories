from flow import *
I={'Kai':26,'Cliff':23,'Gray':7,'Doctor':20}
s='const M = "\\xFF&  \\xFF&  \\xFF&  \\xFF&\\x05"\n'+'Proc034(2, 1)\nProc0C8()\nProc035(2, 1)\nProc037(30)\nTalkOpen()\n'+''.join(f'Proc039(1, GetEntityLocation({i}))\nProc039(2, GetEntityX({i}))\nProc039(3, GetEntityY({i}))\nProc039(4, GetEntityFacing({i}))\nTalkMessage(M)\n' for i in I.values())+'TalkClose()\n'
rom('wh',{347:s})
for k,(dd,h) in enumerate((((3,1,1),10),((3,1,9),10),((3,1,9),14),((3,1,9),19),((3,1,10),10),((3,1,10),14))):
    play(R+'build/tmp-wh.gba',f'K{k}_',LOAD+married('none')+[day(*dd),H(h)]+CLOCK+['300']+'shot a 60'.split()*4,FY)
sheet('K','kai.png',4)

import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import rom,run_,H,go,WALK,day,Y3
MAR=f'poke={0x4E0C+0x1D6C+0x16:x}:4001'
C='const K = "Kai \\xFF&  \\x05"\nconst P = "Pop \\xFF&  \\x05"\n'
Q='TalkOpen()\nProc039(1, GetEntityLocation(26))\nTalkMessage(K)\nProc039(1, GetEntityLocation(3))\nTalkMessage(P)\nTalkClose()\n'
rom('r',347,C+go(30,120,150,0,'Proc0C8()\nProc03F(569, 1)\n')+Q); rom('n',347,C+go(30,120,150,0,'Proc0C8()\n')+Q)
T=[('r',1,(3,3,4),h) for h in(6,9,12,14,18,20)]+[('r',0,(3,3,4),9),('n',1,(3,3,4),12),('n',0,(3,1,9),12),('r',1,(3,0,1),12)]
if __name__=="__main__":
  for i,(r,m,d,h) in enumerate(T): run_(r,Y3,f'o{i}_',WALK+[day(*d),H(h)]+([MAR] if m else [])+'a 320 shot a 60 shot'.split())

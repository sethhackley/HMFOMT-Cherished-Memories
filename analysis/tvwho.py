from tv444b import *
import os
ids=[i for i in [*range(300,321),*range(323,620),*range(900,1110)]]
rom('who',{i:f'TalkOpen()\nTalkMessage("SCRIPT {i}\\x05")\nTalkClose()\n' for i in ids})
import where_kai
at444('T4_',R+'build/tmp-who.gba','shot a 90 shot a 90 shot a 90 shot'); sheet('T4_','kai.png',4)

trace('T5_',A+'saves/boy_Mary_wed.sav',['600','start','120','start','120','a','120','a','480',f'poke={G+0x12:x}:{4|2<<5:02x}',f'poke={G+0x13:x}:{0x78|42>>3:02x}','30']+'up:60 10 a 60 shot a 90 shot a 90 shot a 90 shot'.split(),R+'build/tmp-who.gba'); sheet('T','kai.png',4)

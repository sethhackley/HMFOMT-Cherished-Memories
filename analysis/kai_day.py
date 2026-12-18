"""The day the beach house is given to Kai: talk to him on the beach in Summer, say yes, watch where he goes."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/Q*'): os.remove(x)
o=P+REC['Kai']+22; v=int.from_bytes(d0[o:o+2],'little')&~0x1c7|5<<6
def go(i,d,h,m,steps,at=(160,140,1)):
    rom('kd',{347:'Proc03F(126, 2)\n'+warp(1,*at,'Proc0C8()\n')})
    play(R+'build/tmp-kd.gba',f'Q{i}_',LOAD+married('none')+[f'poke={o:x}:{v&255:02x}{v>>8:02x}',day(3,1,d),f'poke={G+0x12:x}:{h|(m&7)<<5:02x}{m>>3:02x}']+CLOCK+['60','shot']+steps,FY)
talk='a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot'.split()
go(0,5,16,50,talk+['down:330','340','shot','2400','shot']+['shot','60']*24)
sheet('Q','kai.png',10); os.remove(R+'build/tmp-kd.gba')

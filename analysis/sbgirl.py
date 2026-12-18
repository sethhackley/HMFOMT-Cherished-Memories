"""A girl's save for the special-bachelor tests (analysis/sbgirl.sav): fomt.sav as a girl, single, the special bytes ready."""
from sb1 import *
GS=R+'analysis/sbgirl.sav'
# fomt.sav's family is the boy's: no child, no baby on the way (P+3 bit 1, stage, age, name; the counter)
NOCHILD=['poke=%x:0c'%(P+3),'poke=%x:0000'%(P+0x28),'poke=%x:00000000'%(P+0x18),'poke=%x:00000000'%(P+0x1C),'poke=%x:00'%(G+0x2144)]
if __name__=='__main__':
    play(R+'build/fomt-plus.gba','SG_',LOAD+married('none')+MAGIC+NOCHILD+['60']+SAVE+['dumpsav='+GS],FY)
    d=ram(LOAD,R+'build/fomt-plus.gba','SGr',GS); print('girl',d[G+0x21B3]>>6,'P',d[P:P+0x30].hex(),'counter',d[G+0x2144],'magic',bytes(d[STORE(special.MAGIC_AT+j)] for j in range(4)))

from newgame import *
G=0x4E0C; FLD=G+0x9DC; A=R+'analysis/'
junk=[f'poke={FLD+4*i+3:x}:{b:02x}' for i,b in [(1000+i,c) for i,c in enumerate(b'BASESTON')]+[(1008,0x2c),(1009,1),(710,1)]]
# a whole session with the marks in memory, then the new game's first pages
play(R+'build/fomt-plus.gba','NG_',['600']+junk+NEW+[f'dumpram={A}z0']+NAME+'a 200 a 200 a 90 a 60 down 20 a 60 a 60 a 60 down 20 a 60 a 60 a 60 a 90 a 60 a 60'.split()+'a 200 '.split()*60+['shot',f'dumpram={A}z1'])
for z in ('z0','z1'):
    d=open(A+z,'rb').read(); print('EGG',z,bytes(d[FLD+4*(1000+i)+3] for i in range(10)),d[FLD+4*710+3],'date',d[G+16:G+19].hex(),'gold',d[G+0x1AA8:G+0x1AAC].hex())

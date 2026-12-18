from cellar import *
import struct
W=warp(0).replace('Proc016(576, 288, 176)','Proc016(29, 32, 110)').replace('288, 176','32, 110')
go('CH_',W,EMPTY+[H(10)],['shot',f'mem=5000000:{A}pal.bin'])
p=open(A+'pal.bin','rb').read(); os.remove(A+'pal.bin')
for r in range(16): print(r,p[32*r:32*r+32].hex(' ',2))

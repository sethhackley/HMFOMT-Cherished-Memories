from cellar import *
d=go('CI_',warp(0),EMPTY+[H(10)],['shot']); F=G+0x1BD8
print(d[F+0x40:F+0x90].hex(' ',4))

from cellar import *
F=G+0x1BD8; tool=lambda i,n=1: [f'poke={F+0x5C:x}:{i:02x}{n:02x}','20']
B1=lambda d,px,py: int.from_bytes(d[FLD+4*(43*py+px):FLD+4*(43*py+px)+3],'little')
hoe=tool(8)+'b 90'.split()
s=['shot','right:8','5','down:50','20']+tool(8)+'b 90 shot down:16 10 b 90 down:16 10 b 90 shot'.split()
s+=tool(50,2)+'up:14 10 b 120 shot'.split()
s+=['up:60','10','right:70','10','up:20','10']+tool(32)+'b 120 shot'.split()
s+=['down:10','5','left:66','10','down:16','10']+'b 100 b 100 shot down:20 10 b 100 shot'.split()
d=go('CJ_',warp(0),EMPTY+[H(10)]+[f'poke={F+0x46:x}:ff'],s,cols=4)
for py in range(7): print(' '.join('%05x'%B1(d,px,py) for px in range(11)))
print(d[F+0x2c:F+0x50].hex(' ',4)); open(A+'run.ram','wb').write(d)

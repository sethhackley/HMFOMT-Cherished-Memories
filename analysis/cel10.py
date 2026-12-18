from cellar import *
F=G+0x1BD8; tool=lambda i,n=1: [f'poke={F+0x5C:x}:{i:02x}{n:02x}','20']
crops=[]
for px in range(11):
    crops+=plot(0,px,0,1,[0,1,2,3,4][px%5],1)+plot(0,px,1,1,5,1)+plot(0,px,2,1,0x14,1)
show=lambda d:[print(' '.join('%05x'%(int.from_bytes(d[FLD+4*(43*py+px):FLD+4*(43*py+px)+3],'little')) for px in range(11))) for py in range(3)]
B='b 100'.split()
fill=['right:60','10','up:30','10']
s=tool(32)+['down:8','10']+B*1+['shot','right:16','10','down:8','10']+B+['shot',f'mem=2000000:{A}m1']+fill+B+['shot',f'mem=2000000:{A}m2','down:16','10','left:30','10','down:8','10']+B+['shot','left:16','10','down:8','10']+B+['shot']
d=go('CK_',warp(0),EMPTY+crops+[H(10)],s,cols=3); show(d)
a=open(A+'m1','rb').read(); b=open(A+'m2','rb').read()
print('can',[(hex(i-F),a[i],b[i]) for i in range(F,F+0x60) if a[i]!=b[i]]); os.remove(A+'m1'); os.remove(A+'m2')

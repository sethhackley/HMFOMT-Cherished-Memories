from cellar import *
crops=[]
for r in range(3):
    for px in range(11):
        for py,(soil,st,age) in enumerate(((2,1,0),(1,1,0),(2,1,2),(2,5,9),(2,2,5),(2,0,0))): crops+=plot(r,px,py,soil,[0,5,10][r]+px%5 if py!=2 else (px*2)%0x14,st,age)
st=[]
for n,(a,b,c) in enumerate(((1,0,0),(1,2,0),(2,4,1),(0,0,0))): st+=[store(694+4*n,a),store(695+4*n,b),store(696+4*n,c)]
read=lambda d,r,px,py: int.from_bytes(bytes(d[FLD+4*(3*(77*r+11*py+px)+b)+3] for b in range(3)),'little')
real=lambda d: [int.from_bytes(d[FLD+4*i:FLD+4*i+3],'little') for i in range(1075)]
pre=[H(10)]
if __name__=='__main__':
    a=run('CL_',SRC,SLEEP,pre,'a 150 a 150 600 shot 600 shot'.split())
    b=run('CL_',SRC,SLEEP,EMPTY+crops+st+pre,'a 150 a 150 600 shot 600 shot'.split())
    c=run('CL_',SRC,warp(1)+SLEEP,EMPTY+crops+st+pre,'a 150 a 150 600 shot 600 shot'.split()); sheet('CL_','kai.png',4)
    print('days',[x[G+16:G+19].hex() for x in (a,b,c)],'field same',sum(x!=y for x,y in zip(real(a),real(b))),sum(x!=y for x,y in zip(real(a),real(c))))
    print('active',c[FLD+4*693+3],'rooms same',all(read(b,r,x,y)==read(c,r,x,y) for r in range(3) for x in range(11) for y in range(7)))
    for r in range(3):
        for py in range(6): print(r,' '.join('%d:%x/%d/%d'%((p:=read(b,r,px,py))&3,p>>2&31,p>>8&15,p>>12&31) for px in range(5)))
    print('stands',[ [b[FLD+4*(694+4*n+k)+3] for k in range(3)] for n in range(4)])
    # does the game ever touch byte 3?
    print('byte3 changed without basement', sum(1 for i in range(1075) if a[FLD+4*i+3]!=__import__('builtins').open(A+'run.ram','rb').read()[FLD+4*i+3]) if 0 else '-')

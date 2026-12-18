from cellar import *
n=int(stage); crops=[]
for r in range(3):
    T=[[0,1,2,3,4],[5,6,7,8,9],[10,11,12,13,14]][r]
    for py in range(7):
        for px in range(11): crops+=plot(r,px,py,1+(px+py)%2 if px%4!=3 else 0,T[px%5],min(5,1+py) if py<6 and px%4!=3 else 0,0)
# a real field to compare with later
d=go('CA_',warp(n,288,160),EMPTY+crops+[H(10)],['shot','down:60','30','shot','right:160','30','shot','down:200','30','shot','left:200','20','shot','up:300','20','shot'],cols=3)
print(bytes(d[FLD+4*i+3] for i in range(690,712)).hex())

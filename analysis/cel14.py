from cellar import *
def S(*l):
    o=[]
    for n,(a,b,c) in enumerate(l): o+=[store(694+4*n,a),store(695+4*n,b),store(696+4*n,c)]
    return o
stand=lambda d:[[d[FLD+4*(694+4*n+k)+3] for k in range(3)] for n in range(4)]
F=G+0x1BD8
T='a 120 shot a 60 shot'.split()
# 1: lumber in hand, at the first stand (36-41,24-26): from above? come from the left side
if __name__=="__main__": d=go('CM_',warp(3,276,200)+'Proc049(89)\n',EMPTY+S((0,0,0),(1,0,0),(2,3,0),(3,5,0))+[H(10)],['shot','right:8','10']+T+['a','100','shot','a','60'],cols=4); print('set',stand(d),d[F+0x54:F+0x58].hex())
if __name__=="__main__": d=go('CN_',warp(3,276,264),EMPTY+S((0,0,0),(1,0,0),(2,3,0),(3,5,0))+[H(10)],['shot','right:8','10']+T+['right:4','10','down:40','10','shot','right:80','10','up:24','10','shot','a','160','shot','a','100','shot','left:20','20','shot'],cols=5); print('small, ripe',stand(d),d[F+0x54:F+0x58].hex())

from cellar import *
GO=G+0x1F78
def at(n,x,y,f): return f'Proc034(2, 1)\nProc016({n}, {x}, {y})\nSetEntityPosition(0, {x}, {y}, {f})\nProc035(2, 1)\n'
NONE=[store(i,0) for i in range(1075)]
W1=['a','300']
if __name__=='__main__':
    d=run('CR_',SRC,'Proc03F(40, 600)\n'+at(40,96,104,1),NONE+[H(12)],['shot','up:30','10','shot','a','60','shot'])
    sheet('CR_','kai.png',4); print(d[G+0x1F64:G+0x1F84].hex(),d[G+500:G+502].hex(),d[G+0x1AA8:G+0x1AAC].hex())

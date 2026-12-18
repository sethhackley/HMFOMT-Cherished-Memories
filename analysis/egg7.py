from egg2 import *
H0=G+0x1F4
def fr(tag,stacks,food,steps):
    d=run(tag,SRC,f'Proc048(45)\n{food}Proc034(3, 1)\nProc0A0()\nProc036(3, 1)\n',[f'poke={H0+1:x}:92',f'poke={H0+8:x}:{stacks}',H(10)],('100 '+steps).split()); print('EGG',tag,d[H0+8:H0+8+12].hex(),'held',d[F+0x54:F+0x58].hex(),'bag',d[F+0x64:F+0x6c].hex())
P='up 30 shot a 60 down 30 right 30 right 30 shot a 60 shot a 60 shot'
fr('EH0_','2d000005',MARKED,P)          # Lv99 on five ordinary ones: refused
fr('EH1_','2d9d0001','',P)              # an ordinary one on a Lv99: swapped
fr('EH2_','2d000005','',P)              # ordinary on ordinary: 6
fr('EH3_','2d9d0001',MARKED,P)          # Lv99 on Lv99: 2
fs=[f for k in range(4) for f in sorted(glob.glob(A+f'shots/EH{k}_*.png'))]; o=Image.new('RGB',(960,640))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%4*240,i//4*160))
o.save(A+'shots/kai.png')

from dogtrap import *
import sys
o=Image.new('RGB',(1440,480))
for lv in (0,1,2):
    for x in glob.glob(A+'shots/DU_*'): os.remove(x)
    # out of the door by a warp, so the room's shape does not matter; then look left, then right
    rom('du',{i:'Proc034(1, 1)\nProc016(2, 228, 140)\nSetEntityPosition(0, 228, 140, 0)\nProc035(1, 1)\n' for i in t})
    steps=LD+[f'poke={H0:x}:{q[H0]&0xfc|lv:02x}','down:4','10','a','400','shot','left:70','shot','up:60','shot','900','shot','left:40','shot','right:150','up:60','shot']
    play(R+'build/tmp-du.gba','DU_',steps,src)
    for k,f in enumerate(sorted(glob.glob(A+'shots/DU_*'))[:6]): o.paste(Image.open(f).convert('RGB'),(k*240,lv*160))
o.save(A+'shots/kai.png')

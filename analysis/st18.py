from st8 import *
fence=lambda t,age=0,hp=1:[obj(43*2+c,t,hp,age) for c in (27,28,29,33)]+[obj(43*r+29,t,hp,age) for r in (3,4)]
def look(tag,t,age=0):
    d=run(tag,SRC,at(2,792,196,0),NONE+bag([])+[day(1,1,5),H(8)]+clear+fence(t,age),['60','shot',f'mem=6000000:{A}v',f'mem=5000000:{A}p']); return open(A+'v','rb').read(),open(A+'p','rb').read()
if __name__=='__main__':
    look('LA_',0x18); look('LC_',0x16,31)
    run('LD_',BOY,at(2,792,196,0),['left:8','20']+NONE+bag([])+[day(1,3,5),H(12)]+clear+fence(0x16,31),['60','shot'])
    run('LE_',SRC,at(2,792,196,0),NONE+bag([])+[day(1,0,5),H(12)]+clear+fence(0x16,31)+[obj(43*2+31,0x16),obj(43*2+35,0x18)],['60','shot'])
    o=Image.new('RGB',(960,640))
    for i,t in enumerate(('LA_','LC_','LD_','LE_')): o.paste(Image.open(A+f'shots/{t}00.png').resize((480,320),0),(i%2*480,i//2*320))
    o.save(A+'shots/kai.png')

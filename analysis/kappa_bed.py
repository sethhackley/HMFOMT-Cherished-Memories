"""Draws the Kappa asleep in bed (mod/data/kappa_bed.txt): his own standing head (frame 2412, eyes shut) on the bed of
goddess_bed.py (Mary's picture without her), 32 x 32. Digits: 1-8 the bed's colours, 9-f his seven (KAPPA_PALETTE in mod/special.py)."""
from sprmap import *
from PIL import Image
R='/var/home/Seth/Projects/fomt-plus/'
W=64
def px(f,ox,oy): return cell(d,F,f,W=W,H=W,ox=ox,oy=oy)
bedpal=[((c&31)*8,(c>>5&31)*8,(c>>10&31)*8) for c in struct.unpack('<16H',frame(d,F,2459)[2])]
bed=px(2459,4,-96)
rows=[[bedpal.index(bed[y*W+x]) if bed[y*W+x] else 0 for x in range(32)] for y in range(32)]
# the bed without Mary (as goddess_bed.py)
top=next(y for y in range(32) if rows[y][4] in range(1,9))
for y in range(top,32):
    for x in range(4,28):
        if rows[y][x]>8 and y<top+8: rows[y][x]={0:7}.get(y-top,8)
        elif rows[y][x]>8: rows[y][x]=7
for y in range(top): rows[y]=[0]*32
blanket=[r[:] for r in rows]
pillow=["787888888888888888888757"]*5+["777555555666666677777767","766777777888888877777777"]
for i,l in enumerate(pillow):
    for x in range(24): blanket[8+i][4+x]=int(l[x],16)
blanket[8][4:28]=[7]*24
# his head: seven colours, the near shades merged
KAPPA=[(40,128,32),(48,176,40),(96,216,64),(152,240,120),(176,208,232),(72,80,48),(248,240,40)]   # 9..f
MERGE={(104,128,80):(72,80,48),(200,248,184):(152,240,120),(208,176,32):(72,80,48),(72,48,24):(72,80,48)}
him=px(2412,16,40)
hy=next(y for y in range(W) if any(him[y*W:y*W+W]))
head=[[9+KAPPA.index(MERGE.get(him[(hy+y)*W+x],him[(hy+y)*W+x])) if him[(hy+y)*W+x] else 0 for x in range(32)] for y in range(14)]
# asleep: in the eye rows (7-9 from the top), his pale eye colours become his skin, and the lower lid row his dark line
for y in (7,8,9):
    for x in range(32):
        if head[y][x]==12 or (head[y][x]==13 and y<9): head[y][x]=11
for x in range(32):
    if head[8][x]==11 and head[8][x-1] in (11,10,9) and 9<=x<=23 and him[(hy+8)*W+x] in ((152,240,120),(200,248,184),(104,128,80)): head[8][x]=14
out=[r[:] for r in blanket]
for y in range(14):
    for x in range(32):
        if head[y][x] and 4<=x<28: out[y+1][x]=head[y][x]
txt='\n'.join(''.join('.' if not v else '%x'%v for v in r) for r in out)+'\n'
open(R+'mod/data/kappa_bed.txt','w').write(txt); print(txt)
for y in range(14): print(''.join('.' if not v else '%x'%v for v in head[y]))
P=bedpal[:9]+KAPPA
im=Image.new('RGB',(3*40,40),(200,190,150))
for y in range(32):
    for x in range(32):
        if out[y][x]: im.putpixel((x+4,y+4),P[out[y][x]])
st=px(2412,16,40)
for y in range(40):
    for x in range(40):
        if st[y*W+x]: im.putpixel((40+x,y),st[y*W+x])
gd=[[int(c,16) if c!='.' else 0 for c in r] for r in open(R+'mod/data/goddess_bed.txt').read().split()[:32]]
GP=[None,(176,136,56),(200,160,112),(224,184,128),(208,200,64),(224,216,104),(232,224,136),(240,232,176),(248,240,208),(88,224,168),(32,136,120),(16,88,48),(48,184,128),(248,184,144),(248,224,184),(248,248,248)]
for y in range(32):
    for x in range(32):
        if gd[y][x]: im.putpixel((80+x+4,y+4),GP[gd[y][x]])
im.resize((im.width*8,im.height*8),0).save(R+'analysis/shots/kappa_bed.png')
print('bed palette', bedpal[:9])

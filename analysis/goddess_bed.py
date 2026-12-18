"""Draws the Harvest Goddess in bed (mod/data/goddess_bed.txt): her own standing head on the bed of Mary's picture, 32 x 32.
Digits: 1-8 the bed's colours, 9-f hers (GODDESS_PALETTE in mod/goddess.py)."""
from sprmap import *
from PIL import Image
W=64
def px(f,ox,oy): return cell(d,F,f,W=W,H=W,ox=ox,oy=oy)
MAP={(88,224,168):9,(32,136,120):10,(16,88,48):11,(48,184,128):12,(248,184,144):13,(248,224,184):14,(248,248,248):15,(192,168,112):2,(248,248,56):4}
bedpal=[((c&31)*8,(c>>5&31)*8,(c>>10&31)*8) for c in struct.unpack('<16H',frame(d,F,2459)[2])]
bed=px(2459,4,-96); her=px(1899,16,40)
rows=[]
for y in range(32):
    r=[]
    for x in range(32):
        v=bed[y*W+x]; r.append(bedpal.index(v) if v else 0)
    rows.append(r)
# the bed without Mary: pillow (as in its first rows at both edges) and blanket
top=next(y for y in range(32) if rows[y][4] in range(1,9)); print('pillow from row',top, 'her rows',[y for y in range(W) if any(her[y*W:y*W+W])][:1])
for y in range(top,32):
    for x in range(4,28):
        if rows[y][x]>8 and y<top+8: rows[y][x]={0:7}.get(y-top,8)
        elif rows[y][x]>8: rows[y][x]=7
for y in range(top): rows[y]=[0]*32
hy=next(y for y in range(W) if any(her[y*W:y*W+W]))
print('\n'.join(''.join('.' if not v else '%x'%v for v in r) for r in rows))
head=[[MAP.get(her[(hy+y)*W+x],0) if her[(hy+y)*W+x] else 0 for x in range(W)] for y in range(20)]
print('\n'.join(''.join('.' if not v else '%x'%v for v in r[:40]) for r in head))
MAP[(160,136,96)]=2
head=[[MAP.get(her[(hy+y)*W+x],0) if her[(hy+y)*W+x] else 0 for x in range(W)] for y in range(17)]
blanket=[r[:] for r in rows]
pillow=["787888888888888888888757"]*5+["777555555666666677777767","766777777888888877777777"]
for i,l in enumerate(pillow):
    for x in range(24): blanket[8+i][4+x]=int(l[x],16)
for r in (8,):
    blanket[r][4:28]=[7]+[7]*22+[7]
def pic(asleep):
    out=[r[:] for r in blanket]
    for y in range(17):
        for x in range(7,27):
            v=head[y][x]
            if y>=14 and not (20<=x<=24): continue           # below the chin only her braid, over the blanket
            if v: out[y][x]=v
    if asleep:
        for y,s in ((8,"2eeffeeee2"),(9,"bebeeebeb"),(10,"ebeeeeebe"),(11,"ddeefeedd")):
            for k,c in enumerate(s): out[y][12+k]=int(c,16)
    return out
G=[None,(176,136,56),(200,160,112),(224,184,128),(208,200,64),(224,216,104),(232,224,136),(240,232,176),(248,240,208),(88,224,168),(32,136,120),(16,88,48),(48,184,128),(248,184,144),(248,224,184),(248,248,248)]
im=Image.new('RGB',(5*40,40),(200,190,150)); txt=''
for k,a in enumerate((1,0)):
    p=pic(a); txt+='\n'.join(''.join('.' if not v else '%x'%v for v in r) for r in p)+'\n\n'
    for y in range(32):
        for x in range(32):
            if p[y][x]: im.putpixel((k*40+x+4,y+4),G[p[y][x]])
for k,f in enumerate((2459,946)):
    q=px(f,4,-96)
    for y in range(32):
        for x in range(32):
            if q[y*W+x]: im.putpixel(((k+2)*40+x+4,y+4),q[y*W+x])
for y in range(40):
    for x in range(40):
        if her[y*W+x]: im.putpixel((160+x,y),her[y*W+x])
im.resize((im.width*8,im.height*8),0).save(R+'analysis/shots/kai.png' if 'R' in globals() else '/var/home/Seth/Projects/fomt-plus/analysis/shots/kai.png')
open('/var/home/Seth/Projects/fomt-plus/mod/data/goddess_bed.txt','w').write(txt); print(txt)

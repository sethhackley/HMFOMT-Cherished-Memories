from dogtrap import *
M=P+0x154; W=A+'saves/boy_Mary_wed.sav'
import romance
z=ram(L,NEW:=R+'build/fomt-plus.gba','q',W)
recs=[(hex(i),z[P+i:P+i+28].hex()) for i in (0x154,)]; print('>>',recs)
for bit in range(8):
    for byte in (22,23,24,25):
        pass
for x in glob.glob(A+'shots/FM*'): os.remove(x)
n=0
for byte in (8,9,10,11,12,13):
    v=z[M+byte]
    run(f'FM{n}_',W,'Proc03F(204, 2)\nProc038(1014)\n',[H(9),f'poke={M+byte:x}:{0 if byte!=13 else 0:02x}','left:4','10'],'200 shot'.split()); n+=1
sheet('FM','kai.png',5)

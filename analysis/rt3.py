from rt2 import *
w=os.environ['WHICH']; GB=A+'saves/boy_Goddess_wed.sav'; Y10=None
fl=lambda n,v:f'Proc03F({n}, {v})\n'
go=lambda n,x='':f'{x}Proc034(2, 1)\nProc038({n})\n'
if w=='home':
    scene('T0_',BOY,1306,0x57,[day(1,3,24),H(18)],'a 110 shot '*18)
    scene('T1_',BOY,825,0x7d,[H(10)],'200 shot '+'a 110 shot '*12)
    scene('T2_',GB,1306,0,[day(1,3,24),H(18)],'a 110 shot '*18); n=19
if w=='ann':      # ten years
    for k,(s,c) in enumerate(((BOY,605),(GB,849))):
        scene(f'T{k}_',s,c,0,[day(11,1,12),H(18)],'60 shot '+'a 90 shot '*4+'down 20 a 90 shot '+'a 90 shot '*8,s=fl(586,10)+f'Proc038({c})\n')
    scene('T2_',BOY,607,0,[H(18)],'60 shot '+'a 90 shot '*10,s=fl(586,10)+'Proc038(607)\n'); n=14
if w=='birth':
    for k,(s,c,dn) in enumerate(((BOY,653,1),(GB,861,1),(BOY,640,1),(BOY,644,1),(BOY,647,1),(BOY,650,1))):
        scene(f'T{k}_',s,c,0,[H(18)],'60 shot a 90 a 90 shot a 90 shot '+'down 15 '*dn+'shot '+'a 90 shot '*10,s=f'Proc038({c})\n')
    n=14
if w=='mail':
    M=romance.RINGS+14; l='for var_0 = 77; var_0 <= 135; ++var_0\n{\nProc0FB(var_0)\n}\n'
    scene('T0_',BOY,157,0,[H(10)],'60 shot '+'a 100 shot '*6,s='var var_0\n'+l+fl(M,1)+'Proc038(157)\n')
    scene('T1_',SRC,157,0,[H(10),day(2,0,14)],'60 shot '+'a 100 shot '*6,s='var var_0\n'+l+'Proc08A(26, 30000)\nProc08A(26, 30000)\nProc038(157)\n')
    scene('T2_',SRC,157,1<<4,[H(10),day(2,0,14)],'60 shot '+'a 100 shot '*6,s='var var_0\n'+l+fl(M,1)+'Proc038(157)\n'); n=7
if w=='misc':
    scene('T0_',BOY,1299,0,[day(1,3,13)],'60 shot '+'a 110 shot '*8)
    scene('T1_',BOY,157,0,[H(10),f'poke={SV(1019):x}:01'],'60 shot '+'a 100 shot '*6,s='Proc038(157)\n')
    for k in range(5): scene(f'T{k+2}_',BOY,1294+k,0,[day(1,3,13),H(10)],'60 shot '+'a 110 shot '*8,s=f'Proc08A({(3,25,21,19,12)[k]}, 30000)\nProc08A({(3,25,21,19,12)[k]}, 30000)\nProc038({1294+k})\n')
    n=9
import glob
if "n" in globals(): film([f'T{k}_' for k in range(8) if glob.glob(A+f'shots/T{k}_*')],n)

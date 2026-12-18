from rt3 import *
M=r=romance.RINGS; S=romance.SCRIPT
if w=='g1':
    scene('T0_',GB,861,0,[H(18)],'60 shot a 90 a 90 a 90 a 90 a 90 shot down 15 shot '+'a 90 shot '*10,s='Proc038(861)\n')
    scene('T1_',A+'saves/my_year1_progress.sav',157,0,[H(10),day(2,0,14)],'60 shot '+'a 100 shot '*3,s='var var_0\nfor var_0 = 77; var_0 <= 135; ++var_0\n{\nProc0FB(var_0)\n}\nProc08A(26, 30000)\nProc08A(26, 30000)\nProc038(157)\n')
    n=14
D='Rick Kai Cliff Gray Doctor'.split()
if w=='gd':       # dinners
    for k,c in enumerate((1388,1384,1391,1386)): scene(f'T{k}_',SRC,S[c],0,[day(1,3,24),H(18)],'a 110 shot '*16)
    n=16
if w=='gs':       # Spring Thanksgiving at the door, and in bed
    who={1153:2,1154:None,1155:None,1157:None}
    for k,c in enumerate((1153,1154,1155,1157)): scene(f'T{k}_',SRC,S[c],0,[day(2,0,14),H(10)],'60 shot '+'a 110 shot '*7,s=''.join(f'Proc08A({i}, 30000)\nProc08A({i}, 30000)\n' for i in (2,7,20,23,26))+f'Proc038({S[c]})\n')
    for k,c in enumerate(('Rick','Kai')): scene(f'T{k+4}_',A+f'saves/fam_{c}_wed.sav',1299,0,[day(2,0,13)],'60 shot '+'a 110 shot '*7)
    n=8
if w=='gb':       # birthdays
    for k,(c,p) in enumerate(zip(D,(649,641,644,647,653))): scene(f'T{k}_',A+f'saves/fam_{c}_wed.sav',p,0,[H(18)],'60 shot a 90 shot a 90 shot down 15 shot '+'a 90 shot '*9,s=f'Proc038({p})\n')
    n=13
if w=='ga':       # ten years
    for k,(c,p) in enumerate(zip(D,(601,589,593,597,605))): scene(f'T{k}_',A+f'saves/fam_{c}_wed.sav',p,0,[H(18)],(k<3)*'a 90 '+'60 shot '+'a 90 shot down 15 '*2+'a 90 shot '*9,s=fl(586,10)+f'Proc038({p})\n')
    for k,(c,p) in enumerate(zip(D[:3],(602,591,595))): scene(f'T{k+5}_',A+f'saves/fam_{c}_wed.sav',p,0,[H(18)],'60 shot '+'a 90 shot '*11,s=fl(586,10)+f'Proc038({p})\n')
    n=12
if w=='gh':
    for k,c in enumerate(D): scene(f'T{k}_',A+f'saves/fam_{c}_wed.sav',1306,0x57,[day(1,3,24),H(18)],'a 110 shot '*12)
    n=12
film([f'T{k}_' for k in range(8) if glob.glob(A+f'shots/T{k}_*')],n)

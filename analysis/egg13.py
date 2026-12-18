from stew_test_saves import *
x=T+'t2.sav'; BAG=bag(['542d9d00'])
show=lambda n,d: print('EGG',n,d[G+16:G+19].hex(),'held',d[F+0x54:F+0x58].hex(),'bag',d[F+0x60:F+0x84].hex(),'steps',d[F+0x5C:F+0x60].hex())
show('saved',run('EL0_',BOY,at(29,264,130,1),['left:8','20']+EMPTY+BAG+D,['shot']+SAVE_,x))
FEST='Proc034(2, 1)\nProc016(6, 198, 260)\nSetEntityPosition(0, 198, 260, 0)\nProc03F(420, 1)\nProc038(1217)\n'
for i,k in enumerate(('','down=l a 60','down=l a 60 down=l a 60','down:6 20 down=l a 60 down=l a 60')): show(k,run(f'EL{i+1}_',x,FEST,['right:8','20',H(11)],f'300 {k} shot'.split()))
os.remove(x)

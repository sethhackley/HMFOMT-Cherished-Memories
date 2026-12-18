from rt3 import *
scene('H1_',SRC,157,0,[H(10)],'60 a 40 shot a 6 shot 6 shot 6 shot 10 shot 10 shot 10 shot 20 shot 40 shot',s='var var_0\nfor var_0 = 77; var_0 <= 135; ++var_0\n{\nProc0FB(var_0)\n}\n'+fl(romance.RINGS+14,1)+'Proc038(157)\n')
scene('H0_',BOY,1305,0,[day(1,3,24),H(18)],'a 110 '*6+'a 4 shot 6 shot 6 shot 10 shot 10 shot 20 shot 30 shot')
film(['H1_','H0_'],9)

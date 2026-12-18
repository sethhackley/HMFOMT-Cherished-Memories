from st10 import *
SAV=A+'saves/kai_base.sav'
R_='right 30 '
for t,n in (('RA_',1),('RB_',4),('RC_',5)): run(t,SAV,at(2,196,330,3),[H(10)],('start 100 '+R_*n+'a 100 shot right 100 shot right 100 shot right 100 shot').split())
film(['MF_','MG_','MH_','MI_','RA_','RB_','RC_'],4)

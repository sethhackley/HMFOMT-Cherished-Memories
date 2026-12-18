import sys; sys.argv=['x','x']
from cel18 import *
import shutil,collections
N='seth_year1_original my_year1_progress live_before_beach live_before_girl LIVE girl_test bachelors_test boy_Goddess_walk kai_base fomt gotz_build_test'.split(); D={}
for n in N:
    shutil.copy(R+'build/fomt-plus.sav' if n=='LIVE' else A+f'saves/{n}.sav',A+'c.sav'); tag='CY9_'; rom(tag,{}); r=R+f'build/tmp-{tag}.gba'
    play(r,tag,f'600 start 120 start 120 a 120 a 480 mem=2000000:{A}z'.split(),A+'c.sav'); os.remove(r)
    d=open(A+'z','rb').read(); D[n]=d[FLD:FLD+4300]; print('SAVE',n,d[G+16:G+19].hex(),'nonzero',sum(v!=0 for v in D[n][3::4]))
import itertools
for a,b in itertools.combinations(N,2):
    df=[i for i in range(1075) if D[a][4*i+3]!=D[b][4*i+3]]; ch=[i for i in range(1075) if D[a][4*i:4*i+3]!=D[b][4*i:4*i+3]]
    if len(df)<400: print('SAVE',a,b,'byte3 differs',len(df),'plots differ',len(ch),'both',len(set(df)&set(ch)),[(i%43,i//43,D[a][4*i:4*i+4].hex(),D[b][4*i:4*i+4].hex()) for i in df[:6]])
os.remove(A+'c.sav'); os.remove(A+'z')

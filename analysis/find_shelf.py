import struct,subprocess,sys
R='/var/home/Seth/Projects/fomt-plus/'; T=0xF89D4; base=open(R+'build/fomt-plus.gba','rb').read()
def shot(ids):
    d=bytearray(base)
    for i in ids: d[T+i*4:T+i*4+4]=base[T+538*4:T+538*4+4]
    open(R+'build/tmp-b.gba','wb').write(d)
    subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-b.gba',R+'analysis/saves/seth_year1_original.sav',R+'analysis/shots/z_']+"600 start 120 start 120 a 120 a 180 shot 200 a 200 shot".split(),check=True,capture_output=True)
    return open(R+'analysis/shots/z_01.png','rb').read()
ref=shot([]); lo,hi=2,1328
if shot(range(lo,hi+1))==ref: print('no script triggered')
else:
    while lo<hi:
        m=(lo+hi)//2
        if shot(range(lo,m+1))!=ref: hi=m
        else: lo=m+1
    print('script in front of player:',lo)

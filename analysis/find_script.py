import struct,subprocess,sys
R='/var/home/Seth/Projects/fomt-plus/'; T=0xF89D4
base=open(R+'build/fomt-plus.gba','rb').read()
L="600 start 120 start 120 a 120 a 180 a 300 left:60 left:60 up:60 up:60 left:60 up:60 right:11 up:20 a:6 150 shot".split()
def shot(ids,tag):
    d=bytearray(base); p=base[T+538*4:T+538*4+4]
    for i in ids: d[T+i*4:T+i*4+4]=p
    open(R+'build/tmp-bisect.gba','wb').write(d)
    out=R+'analysis/shots/'+tag
    subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-bisect.gba',R+'analysis/saves/fomt.sav',out]+L,check=True,capture_output=True,timeout=60)
    return open(out+'00.png','rb').read()
ref=shot([],'b_ref_')
lo,hi=200,1328
allr=shot(range(lo,hi+1),'b_all_')
print('range changes result:',allr!=ref)
if allr!=ref:
    while lo<hi:
        mid=(lo+hi)//2
        if shot(range(lo,mid+1),'b_x_')!=ref: hi=mid
        else: lo=mid+1
    print('clock script id',lo); shot([lo],'b_hit_')

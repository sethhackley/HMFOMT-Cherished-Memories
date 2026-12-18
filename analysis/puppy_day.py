"""Data 2 of puppy-test: give the puppy, go in, visit the same day; sleep, visit again."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy_rooms import *
import re
nm=subprocess.run(['distrobox','enter','fomt-dev','--','arm-none-eabi-nm',R+'build/obj/husband.elf'],capture_output=True,text=True).stdout
V=int(re.search(r'(\w+) . puppy_vtable',nm)[1],16)
for q in glob.glob(A+'shots/PT*'): os.remove(q)
for k,(who,l,x,y) in enumerate((('May',41,100,124),('Stu',14,120,118))):
    tmp=R+'build/tmp-pd.sav'; shutil.copy(R+'build/puppy-test.sav',tmp); r=R+'build/tmp-pd.gba'; n=[0]
    # asleep first, then the visit: the table does one or the other by the hour
    rom('pd',{i:f'if Func03E(3) >= 12\n{{\n{SLEEP}}}\nelse\n{{\n{warp(l,x,y,1)}}}\n' for i in t})
    def mark(): n[0]+=1; return [f'mem=2000000:{A}pd{n[0]}.bin','shot']
    IN='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
    st=L+OUT['girl']+'a 130 '.split()*8+(['down:4','20'] if who=='Stu' else [])+'a 130 '.split()*7+['900']+mark()+IN+mark()
    st+='right:26 10 up:40 10 left:60 10 down:4 10'.split()+mark()+'a 500'.split()+mark()+['150']+mark()
    play(r,f'PT{k}_',st,tmp); os.remove(tmp); os.remove(r)
    for i in range(n[0]):
        f=A+f'pd{i+1}.bin'; d=open(f,'rb').read(); os.remove(f); print('>>',who,i,d[G+16:G+19].hex(),'state',d[D+0x2E]>>5,d[D+0x2F]>>6,'puppy',[hex(struct.unpack_from('<H',d,j-0x10)[0]) for j in range(0,len(d)-4,4) if struct.unpack_from('<I',d,j)[0]==V])
sheet('PT','kai.png',4)

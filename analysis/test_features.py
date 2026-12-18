import struct,subprocess,sys
R='/var/home/Seth/Projects/fomt-plus/'; T=0xF89D4
base=open(R+'build/fomt-plus.gba','rb').read()
L="600 start 120 start 120 a 120 a 180 a 300 left:60 left:60 up:60 up:60 left:60 up:60 right:11 up:20 a:6 150 shot".split()
def mk(name,data=None,sid=None):
    d=bytearray(base)
    if data is None: p=struct.unpack_from('<I',base,T+4*sid)[0]
    else: d[0xC00000:0xC00000+len(data)]=data; p=0x08C00000
    struct.pack_into('<I',d,T+4*347,p); open(R+'build/tmp-'+name+'.gba','wb').write(d)
def run(name,steps): print(subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+name+'.gba',R+'analysis/saves/fomt.sav',R+'analysis/shots/f_'+name+'_']+L+steps,capture_output=True,text=True).stdout)
mk('book',sid=316); run('book',"up 30 up 30 shot a 60 shot a 200 shot a 120 shot a 120 shot".split())
t=open(R+'mod/gen/0467_won_counter.mary',encoding='latin-1').read()
t=t.replace('if GetEntityFacing(0) != 3 || GetEntityLocation(29) != 13','if var_0 == 12345').replace('    Proc083(29)\n','').replace('if Func07F(29) >= 100','if 1 == 1').replace('if Func040()\n','if var_0 == 777\n').replace('switch Func041()','switch var_2').replace('switch Func044()','switch 90').replace('    var_1 = 0\n    var_3 = 0\n','    var_1 = 0\n    var_2 = 1\n    var_3 = 0\n',1).replace('Proc046()\n','\n')
import tempfile,os
w=tempfile.mkdtemp(); open(w+'/a.mary','w',encoding='latin-1').write(t)
c=subprocess.run(['cpp','-P','-I',R,w+'/a.mary'],capture_output=True,check=True).stdout; open(w+'/b.mary','wb').write(c)
subprocess.run([R+'tools/mary/target/release/mary','compile',w+'/b.mary','-o',w+'/o.bin','--binary'],check=True)
mk('won',open(w+'/o.bin','rb').read()); run('won',"a 60 shot down 20 a 90 shot a 60 shot a 120 shot a 120 shot".split())

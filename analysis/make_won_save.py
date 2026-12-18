import re,struct,subprocess,sys,tempfile
R='/var/home/Seth/Projects/fomt-plus/'; T=0xF89D4
base=open(R+'build/fomt-plus.gba','rb').read(); ORIG=R+'analysis/saves/seth_year1_original.sav'; FARMER=0x69E4
def comp(body,sid):
    w=tempfile.mkdtemp(); open(w+'/a.mary','w',encoding='latin-1').write('#include "tools/mary/goodies/lib_fomt.txt"\nscript %d T\n{\n%s}\n'%(sid,body))
    c=subprocess.run(['cpp','-P','-I',R,w+'/a.mary'],capture_output=True,check=True).stdout; open(w+'/b.mary','wb').write(c)
    subprocess.run([R+'tools/mary/target/release/mary','compile',w+'/b.mary','-o',w+'/o.bin','--binary'],check=True); return open(w+'/o.bin','rb').read()
def rom(name,sid,body):
    d=bytearray(base); b=comp(body,sid); d[0xC00000:0xC00000+len(b)]=b; struct.pack_into('<I',d,T+4*sid,0x08C00000); open(R+'build/tmp-'+name+'.gba','wb').write(d)
def run(name,sav,tag,steps): print(subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+name+'.gba',sav,R+'analysis/shots/'+tag]+steps,capture_output=True,text=True,timeout=100))
show='TalkOpen()\nProc039(1, Func07F(29))\nTalkMessage(M)\nTalkClose()\n'
rom('set',322,'const M = "Won: \\xFF&\\x05"\n'+show+'Proc080(29, 150)\n'+show)
items=['015a0000','015a0000','00000000','00120000','01300000','01250000']  # 2 golden lumber, turnip, golden egg, weeds, goddess jewel
pokes=[f'poke={FARMER+0x60:x}:08000000']+[f'poke={FARMER+0x68+4*i:x}:{h}' for i,h in enumerate(items+['00ab0000'])]+[f'poke={FARMER+0x84:x}:08000000',f'poke={FARMER+0x8c:x}:'+'5100'*6]
load='600 start 120 start 120 a 120 a 480'.split()
if __name__=='__main__':
    run('set',ORIG,'s_',load+pokes+'a 150 shot a 150 shot a 200 shot'.split()+sys.argv[1:])

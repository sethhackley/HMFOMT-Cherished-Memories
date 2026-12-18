import re,subprocess,tempfile,sys
R='/var/home/Seth/Projects/fomt-plus/'
src=open(R+'analysis/test_features.py').read()
head=src[:src.index("mk('book'")]
exec(head)
def comp(text):
    w=tempfile.mkdtemp(); open(w+'/a.mary','w',encoding='latin-1').write(text)
    c=subprocess.run(['cpp','-P','-I',R,w+'/a.mary'],capture_output=True,check=True).stdout; open(w+'/b.mary','wb').write(c)
    subprocess.run([R+'tools/mary/target/release/mary','compile',w+'/b.mary','-o',w+'/o.bin','--binary'],check=True); return open(w+'/o.bin','rb').read()
inc='#include "tools/mary/goodies/lib_fomt.txt"\nscript 347 T\n{\n'
for n in (41,54):
    mk('p%d'%n,comp(inc+f'Proc034(3, 1)\nProc09B({n})\nProc035(3, 1)\n}}\n')); run('p%d'%n,'200 shot down:60 60 shot down:120 60 shot'.split())
# money before and after the same payment call Won's script makes
show='TalkOpen()\nProc039(1, Func0EF())\nTalkMessage(M)\nTalkClose()\n'
mk('pay',comp(inc+'const M = "Gold: \\xFF&\\x05"\n'+show+'Proc0F0(100000)\n'+show+'}\n')); run('pay','60 shot a 150 shot'.split())

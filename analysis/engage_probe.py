from family import *
def go(s,steps,tag):
    rom('eg',{i:s for i in t}); f=A+'eg.bin'
    play(R+'build/tmp-eg.gba',tag,L+[day(1,1,12),H(9),f'poke={P+REC["Kai"]+20:x}:60ea']+steps+['mem=2000000:'+f],B); return open(f,'rb').read()
for x in glob.glob(A+'shots/K*'): os.remove(x)
a=go('Proc037(1)\n',['a','300'],'J_')
b=go(f'Proc03F({F[89]}, 1)\nProc034(2, 1)\nProc038({romance.SCRIPT[38]})\n','a 300 shot'.split()+'a 150 a 150 shot'.split()*7+'shot 300 shot'.split(),'K_')
print('>>',[(hex(i-P),a[i],b[i]) for i in range(P,P+0x50) if a[i]!=b[i]],'rec',a[P+REC['Kai']+20:P+REC['Kai']+24].hex(),b[P+REC['Kai']+20:P+REC['Kai']+24].hex()); print('>>',[(hex(i-G),a[i],b[i]) for i in range(G,G+0x2400) if a[i]!=b[i] and not P<=i<P+0x2a0][:40])
sheet('K','kai.png',5)

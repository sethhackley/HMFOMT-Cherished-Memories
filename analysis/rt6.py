from rt3 import *
one='a 120 a 60 a 60 b 200 b 60 b 60'.split()
steps=[]
for k in range(45): steps+=['a','400','b','60','b','60','b','60',f'mem=2000000:{A}m{k}']
d=run('V0_',SRC,SLEEP,NONE+rings(0)+[H(20)],['300']+steps)
l=[]
for k in range(45):
    r=open(A+f'm{k}','rb').read(); os.remove(A+f'm{k}'); l.append((r[G+17],r[SV(1019)]))
print('EGG',l)

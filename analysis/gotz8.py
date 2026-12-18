from gotz4 import *
from gotz2 import G
hp=lambda a,b: f'poke={g+a:x}:{b}'
rom('h',347,G('Proc03F(40, 999)\n')); rom('s',347,go(1,160,520,3)); rom('i',347,go(1,160,490,3))
O=lambda *p: WALK+[day(3,1,2),H(12),*p,'a','300','a','60','a','100','shot']
f=R+'analysis/v.bin'
def info(t):
    d=open(f,'rb').read(); print(t,'gotz',hex(d[B]),'gold',int.from_bytes(d[g+0x1AA8:g+0x1AAC],'little'))
dn='down 10 '
run_('h',Y3,'d0_',O(hp(0x1f4,'0076'))+(dn*2+'shot a 60 a 60 shot a 60 a 60').split()+['dumpram='+f]); info('first extension')
run_('h',Y3,'d1_',O(hp(0x1f4,'0176'))+(dn*2+'shot a 60 a 60 shot a 60 a 60').split()+['dumpram='+f]); info('second extension')
run_('h',Y3,'d2_',O(hp(0x1f4,'0276'),hp(0x410,'8a'),hp(0x5f0,'94'))+(dn*3+'shot '+dn*3+'shot '+dn*3+'shot a 100 shot').split())
run_('s',Y3,'d3_',WALK+[day(3,0,9),H(10),f'poke={B:x}:3e01']+'a 300 shot 250 shot'.split())
run_('i',Y3,'d4_',WALK+[day(3,1,5),H(10),f'poke={B:x}:3e01']+'a 300 shot 250 shot'.split())

from where_kai import *
for k,(slot,f) in enumerate(((1,'baby'),(2,'baby'),(1,'child'),(2,'child'))):
    trace(f'Z{k}_',R+f'build/{f}-test.sav','600 start 120 start 120'.split()+(['left','40'] if slot==1 else [])+'a 120 a 480 W'.split())
for n in ('wed','preg','birth','crawl'):
    trace('Y'+n,sav('Kai',n),L+['W',H(19),f'poke={G+0x13:x}:1e','60','W',H(21),'60','W'])

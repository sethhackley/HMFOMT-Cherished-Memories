from st8 import *
T='down=l 10 a 40'
day5=[day(1,1,5),H(8)]
for i,it in enumerate(('01280000','01310000')):
    run(f'FP{i}_',SRC,at(2,700,230,0),NONE+bag([it]*4)+day5+clear,stones(10)+f'mem=2000000:{A}z0 {T} right:14 10 mem=2000000:{A}z2 a 60 mem=2000000:{A}z1 shot'.split())
    a,b,c=[open(A+k,'rb').read() for k in('z0','z2','z1')]
    print('EGG',it,'held',a[F+0x54:F+0x58].hex(),b[F+0x54:F+0x58].hex(),c[F+0x54:F+0x58].hex(),[(i,hex(int.from_bytes(c[FLD+4*i:FLD+4*i+4],'little'))) for i in range(1075) if c[FLD+4*i:FLD+4*i+3]!=b[FLD+4*i:FLD+4*i+3]])
    import struct; w=struct.unpack_from('<33I',c,0x3ff00); print('EGG probe',w[0],[hex(x) for x in w[1:9]],[hex(x) for x in w[17:25]])

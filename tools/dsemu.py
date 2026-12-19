#!/usr/bin/env python3
"""Headless melonDS (libretro) runner for Harvest Moon DS: emu.py ROM SAVE|- OUTPREFIX STEP...
STEP: N = run N frames, KEY or KEY+KEY[:frames] = hold then release, shot = save PNG,
touch=X,Y[:frames] = touch the bottom screen at X,Y (0-255, 0-191),
savestate=FILE / loadstate=FILE."""
import ctypes as C, struct, sys, zlib, pathlib, os
CORE="/var/home/Seth/.var/app/org.libretro.RetroArch/config/retroarch/cores/melondsds_libretro.so"
KEYS=dict(b=0,y=1,x=9,select=2,start=3,up=4,down=5,left=6,right=7,a=8,l=10,r=11)
L=C.CDLL(CORE); held=set(); frame=[None]; fmt=[0]; touch=[None]
ENV=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p); VID=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
AUD=C.CFUNCTYPE(None,C.c_int16,C.c_int16); AUB=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t)
POL=C.CFUNCTYPE(None); INP=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
SYS=pathlib.Path(os.environ.get("DSEMU_DIR",pathlib.Path(__file__).resolve().parent.parent/"build/dsemu")); SYS.mkdir(parents=True,exist_ok=True)
tmp=C.c_char_p(str(SYS).encode())        # the core's system and save folder (it scans it and makes SD card images there)
class MD(C.Structure): _fields_=[("flags",C.c_uint64),("ptr",C.c_void_p),("offset",C.c_size_t),("start",C.c_size_t),("select",C.c_size_t),("disconnect",C.c_size_t),("len",C.c_size_t),("space",C.c_char_p)]
class MM(C.Structure): _fields_=[("d",C.POINTER(MD)),("n",C.c_uint)]
maps={}
# core settings we answer; DSEMU_OPT="name=value,..." adds more
OPTS={b"melonds_touch_mode":b"pointer"}
for kv in filter(None,os.environ.get("DSEMU_OPT","").split(",")): k,v=kv.split("="); OPTS[k.encode()]=v.encode()
OPTS={k:C.c_char_p(v) for k,v in OPTS.items()}; UPD=[False]
ASKED=set()
def asked(port,dev,idx,i):
    ASKED.add((port,dev,idx,i))
    return pointer(i) if dev==6 else int(port==0 and dev==1 and i in held)
def pointer(i):
    if touch[0] is None: return 0
    x,y=touch[0]
    return [int(x/256*65535-32768),int((192+y)/384*65535-32768),1][i] if i<3 else 0
import os
def env(cmd,d):
    if os.environ.get("ASKED"): ASKED.add(("env",cmd))
    if cmd==65572:
        m=C.cast(d,C.POINTER(MM))[0]
        for i in range(m.n): maps[m.d[i].start]=((m.d[i].ptr or 0)+m.d[i].offset,m.d[i].len)
        return True
    if cmd==10: fmt[0]=C.cast(d,C.POINTER(C.c_int))[0]; return True
    if cmd==17:                                   # GET_VARIABLE_UPDATE: yes, once, so the core reads its settings
        C.cast(d,C.POINTER(C.c_bool))[0]=not UPD[0]; UPD[0]=True; return True
    if cmd==15:                                   # GET_VARIABLE: the touch screen follows the pointer
        v=C.cast(d,C.POINTER(C.c_char_p*2))[0]
        if os.environ.get("ASKED"): ASKED.add(("var",v[0]))
        if v[0] in OPTS: C.cast(d,C.POINTER(C.c_char_p*2))[0][1]=OPTS[v[0]]; return True
        return False
    if cmd in (9,31): C.cast(d,C.POINTER(C.c_char_p))[0]=tmp; return True
    return False
def vid(p,w,h,pitch):
    if p: frame[0]=(C.string_at(p,pitch*h),w,h,pitch)
cbs=[ENV(env),VID(vid),AUD(lambda a,b:None),AUB(lambda p,n:n),POL(lambda:None),
     INP(lambda port,dev,idx,i:asked(port,dev,idx,i))]
for n,c in zip("environment video_refresh audio_sample audio_sample_batch input_poll input_state".split(),cbs):
    getattr(L,"retro_set_"+n)(c)
class GI(C.Structure): _fields_=[("path",C.c_char_p),("data",C.c_void_p),("size",C.c_size_t),("meta",C.c_char_p)]
def png(path):
    d,w,h,p=frame[0]; rows=b""
    for y in range(h):
        rows+=b"\0"
        for x in range(w):
            if fmt[0]==1: b,g,r=d[y*p+x*4:y*p+x*4+3]
            else:
                v=struct.unpack_from("<H",d,y*p+x*2)[0]
                r,g,b=((v>>11)<<3,((v>>5)&63)<<2,(v&31)<<3) if fmt[0]==2 else (((v>>10)&31)<<3,((v>>5)&31)<<3,(v&31)<<3)
            rows+=bytes((r,g,b))
    ch=lambda t,b:struct.pack(">I",len(b))+t+b+struct.pack(">I",zlib.crc32(t+b))
    open(path,"wb").write(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+ch(b"IDAT",zlib.compress(rows))+ch(b"IEND",b""))
def run(n):
    for _ in range(n): L.retro_run()
rom=pathlib.Path(sys.argv[1]).read_bytes(); buf=C.create_string_buffer(rom,len(rom))
L.retro_init(); L.retro_load_game.restype=C.c_bool
assert L.retro_load_game(C.byref(GI(sys.argv[1].encode(),C.cast(buf,C.c_void_p),len(rom),None)))
L.retro_get_memory_data.restype=C.c_void_p; L.retro_get_memory_size.restype=C.c_size_t
if sys.argv[2]!="-":
    s=pathlib.Path(sys.argv[2]).read_bytes(); C.memmove(L.retro_get_memory_data(0),s,min(len(s),L.retro_get_memory_size(0)))
n=0
for st in sys.argv[4:]:
    if st=="shot": png(f"{sys.argv[3]}{n:02d}.png"); n+=1
    elif st.startswith("mem="):
        a,f=st[4:].split(":"); q,l=maps[int(a,16)]; pathlib.Path(f).write_bytes(C.string_at(q,l))
    elif st=="maps": print({hex(k):v[1] for k,v in maps.items()})
    elif st.startswith("dumpram="): pathlib.Path(st[8:]).write_bytes(C.string_at(L.retro_get_memory_data(2),L.retro_get_memory_size(2)))
    elif st.startswith("poke="):
        a,h=st[5:].split(":"); b=bytes.fromhex(h); C.memmove(L.retro_get_memory_data(2)+int(a,16),b,len(b))
    elif st.startswith("dumpsav="): pathlib.Path(st[8:]).write_bytes(C.string_at(L.retro_get_memory_data(0),L.retro_get_memory_size(0)))
    elif st.startswith("down="): held.update(KEYS[x] for x in st[5:].split("+")); run(8)    # stays down until the next press ends
    elif st.startswith("savestate="):
        L.retro_serialize_size.restype=C.c_size_t; n2=L.retro_serialize_size(); b=C.create_string_buffer(n2)
        assert L.retro_serialize(b,C.c_size_t(n2)); pathlib.Path(st[10:]).write_bytes(b.raw)
    elif st.startswith("loadstate="):
        b=pathlib.Path(st[10:]).read_bytes(); assert L.retro_unserialize(C.c_char_p(b),C.c_size_t(len(b)))
    elif st.startswith("touch="):
        xy,_,f=st[6:].partition(":"); touch[0]=tuple(int(v) for v in xy.split(",")); run(int(f or 6)); touch[0]=None; run(12)
    elif st.isdigit(): run(int(st))
    else:
        k,_,f=st.partition(":"); held.update(KEYS[x] for x in k.split("+")); run(int(f or 6)); held.clear(); run(12)
print("shots",n)
import os
if os.environ.get("ASKED"): print(sorted(map(str,ASKED)))

import subprocess,sys
R='/var/home/Seth/Projects/fomt-plus/'
NAME='a 30 start 30 a 90 a 90'.split()          # one letter, End, Yes
NEW='600 start 120 start 120'.split()+NAME+['a','120']+NAME+NAME
def play(rom,tag,steps,sav='-'):
    p=subprocess.run([sys.executable,R+'tools/emu.py',rom,sav,R+'analysis/shots/'+tag]+steps,capture_output=True,text=True); print(tag,p.returncode,p.stderr[-200:])
if __name__=='__main__': play(R+'build/fomt-plus.gba','NI_',NEW+'shot 200 shot 200 shot 200 shot'.split()+'a 100 a 60 a 60 a 60'.split()*0)

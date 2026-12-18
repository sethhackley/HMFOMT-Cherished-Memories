from tv444b import *
rom('ap',{i:'TalkOpen()\nTalkMessage("My Sis is nice, she\\x81\\x66s good.\\r\\nI don\\x81\\x66t know\\x81\\x63\\x81\\x63 \\x81\\x67Auntie\\x81\\x68\\r\\nShe\'s good.\\x05")\nTalkClose()\n' for i in t})
for x in glob.glob(A+'shots/AP_*'): os.remove(x)
play(R+'build/tmp-ap.gba','AP_',L+['down:4','10','a','300','shot'],A+'saves/kai_base.sav'); sheet('AP_','kai.png',1)

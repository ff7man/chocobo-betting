# Generates race_gen.c from the decompiled PSX sources + tables from your own disc files.
import re,struct,sys
sys.path.insert(0,'choco_sim')
from unpack import chunk
S='ff7-decomp-psx/src/mini/chocobo/'
rd=lambda f:open(S+f).read().replace('\r','')
racer,bet,data,angle=rd('ch_racer.c'),rd('ch_bet.c'),rd('ch_data.c'),rd('ch_angle.c')
def func(src,sig):
    i=src.index(sig); j=src.index('{',i); d=0
    for k in range(j,len(src)):
        d+={'{':1,'}':-1}.get(src[k],0)
        if d==0: return src[i:k+1]+'\n'
def cut(s,a,b):  # remove from a up to (not including) b
    i=s.index(a); j=s.index(b,i); return s[:i]+s[j:]
item=func(racer,'void ChocoboApplyItemEffect(')
setup=func(racer,'void func_800A34A8(void) {')
setup=setup[:setup.rindex('    for (i = 0; i < NUM_CHOCOBO; i++) {')]+'}\n'
setup=re.sub(r'    ChocoboModel\\* model;\\n','',setup)
rank=func(racer,'void ChocoboUpdateRanking(void) {').replace('func_800A6E50(1);',';').replace('func_800A6E50(0);',';')
upd=func(racer,'void ChocoboUpdateRacer(s32 id) {')
upd=cut(upd,'    model = &D_800B1254','    for (i = 0; i < NUM_CHOCOBO; i++) {\n        if (i == self)')  # animation only
upd=upd[:upd.index('    gte_ldv0(')]+'}\n'
upd=re.sub(r'    (ChocoboModels?\*|ChocoboModelAnim\*) \w+;\n','',upd)                                          # drawing only
move=func(racer,'void func_800A500C(s16 id) {')
move=move.replace('*(u8**)D_800F5084->unk34','LINE').replace('*(s8**)D_800F5084->unk34','(s8*)LINE')
prize=func(bet,'void ChocoboSetPrizeTable(void) {')
prize=prize[:prize.index('    for (k = 0; k < 3; k++) {')]+'}\n'   # cell rendering only
rtype=racer[racer.index('// Expanded view of the existing Chocobo'):racer.index('} ChocoboRacer;')+15]
helpers=''.join(func(racer,'static inline '+n) for n in ('s32 ChocoboRacerAbs','ChocoboTrackSegment* ChocoboRacerSegment','s32 ChocoboRacerNextPosition'))
priv=rd('chocobo_private.h')
ctype=priv[priv.rindex('typedef struct {',0,priv.index('} Chocobo; // size')):priv.index('} Chocobo; // size')+11]
def table(name):
    i=data.index(name); i=data.rindex('\n',0,i)+1; return data[i:data.index(';',i)+1]
prizes=''.join('static int P%s[]={%s};\n'%(n,','.join(re.findall(r'-?\d+',re.sub(r'//.*','',m.split(n+',',1)[1]))) ) for n in ('D_800B22D0','D_800B232C','D_800B2380','D_800B23C0') for m in [data[data.index(n+','):data.index(');',data.index(n+','))]])
classes=re.search(r'D_800B12E8\[[^\]]*\]\s*=\s*\{(.*?)\};',racer+data,re.S)
classes=classes.group(1) if classes else '{2500,500,1700,200},{3000,600,2200,300},{3500,700,3000,500},{5000,800,4000,500}'
exe=open('disc/SCUS_941.63','rb').read(); base=struct.unpack_from('<I',exe,0x18)[0]
def tab(name,addr,n): return 'static const s16 %s[]={%s};\n'%(name,','.join(map(str,struct.unpack_from('<%dh'%n,exe,addr-base+0x800))))
tracks=''
for nm,lba in (('SHORT',0x33E),('LONG',0x293)):
    t=chunk(lba); n,unk4,segp=struct.unpack_from('<iiI',t); linep=struct.unpack_from('<I',t,0x34)[0]
    tracks+='static const u8 %s_SEG[]={%s};\nstatic const u8 %s_LINE[]={%s};\n#define %s_N %d\n#define %s_U4 %d\n'%(
      nm,','.join(map(str,t[segp-0x80110000:segp-0x80110000+n*24])),nm,','.join(map(str,t[linep-0x80110000:linep-0x80110000+n*8])),nm,n,nm,unk4)
    print(nm,n,unk4,file=sys.stderr)
setup,upd=(re.sub(r'\n[ \t]*Chocobo(Model|Models|ModelAnim)\*[ \t]+\w+;','',x) for x in (setup,upd))
head=open('choco_sim/shim.h').read(); main=open('choco_sim/main.c').read()
open('choco_sim/race_gen.c','w').write('\n'.join([head,ctype,rtype,
 tab('RSIN',0x8004AE54,1025),tab('SQRT',0x8004B668,192),tab('NORM',0x8004B7FC,192),
 '#include "../ff7-decomp-psx/src/mini/chocobo/acos.h"',tracks,prizes,'static struct{int stamina,staminaRange,speed,speedRange;} D_800B12E8[4]={%s};'%classes,
 'static u8 D_800B22C8[8];',open('choco_sim/globals.h').read(),
 func(angle,'inline s32 ChocoboCalcAngle(').replace('inline','static'),func(angle,'s32 ChocoboCalcAngleToPoint('),
 helpers,item,setup,rank.replace('ChocoboUpdateRacer(i)','ChocoboUpdateRacer(i)'),upd,move,prize,main]))

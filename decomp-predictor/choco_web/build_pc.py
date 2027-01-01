# Generates pc_gen.cpp from the decompiled PC race code (+ your chocobo.lgp) and compiles it to pc.wasm.
import re,struct,subprocess,glob,os,json
R='ff7-pc-decomp/'
rd=lambda f:open(R+f).read().replace('\r','')
upd=rd('src/ff7/chocobo/chocobo_racer_state_update.cpp'); bet=rd('src/ff7/chocobo/chocobo_bet_and_result_screens.cpp')
spr=rd('src/ff7/chocobo/chocobo_engine_frame_sprites.cpp'); ang=rd('src/ff7/chocobo/chocobo_heading_angles.cpp')
types=rd('include/ff7/types/chocobo.h'); enums=rd('include/ff7/enums/chocobo.h')

def func(src,name):
    m=re.search(r'^[A-Za-z][^;\n]*\b%s\([^;]*?\)\s*\{'%name,src,re.M); i=m.start(); j=m.end()-1; d=0
    for k in range(j,len(src)):
        d+={'{':1,'}':-1}.get(src[k],0)
        if d==0: return src[i:k+1]+'\n'
def struct_(name):
    i=types.index('typedef struct %s {'%name); j=types.index('} %s;'%name,i); return types[i:j+len(name)+3]+'\n'
def array(src,decl):
    i=src.index(decl); return src[i:src.index(';',i)+1]+'\n'

build=func(upd,'Mini_ChocoboRaceBuildRacers')
build=build[:build.index('    for (frame.racerIndex = 0; frame.racerIndex < 6; frame.racerIndex++) {\n        frame.racer = &g_ChocoboRacers[frame.racerIndex];\n        frame.racerEntry')]+'}\n'  # tinting only
build=re.sub(r'\n +frame\.racer->heading = \(\(short \(__cdecl.*',  '', build)        # value is overwritten below
build=build.replace('frame.engineContext = (int)GetEngineContext();','')
coll=func(upd,'Mini_ChocoboRaceUpdateRacerAnimationAndCollisions')
coll=coll[:coll.index('    g_ChocoboRacerOnScreen[racerIndex] = 0;')]+'}\n'           # projection only
adv=func(upd,'Mini_ChocoboRaceAdvanceRacerAlongCourse')
rank=func(upd,'Mini_ChocoboRaceRankAndUpdateRacers')
rank=rank[:rank.index('    if (g_ChocoboPlayerRides != 0)')]+'}\n'                      # camera only
prize=func(bet,'Mini_ChocoboRaceBuildBetGrid')
cut=prize.index('    for (frame.prizeIndex = 0; frame.prizeIndex < 3;',prize.index('frame.cellKinds[frame.swapIndexB] = frame.swapTmp;'))
prize=prize[:cut]+'}\n'
finish=spr[spr.index('        case CHOCOBO_RACE_PHASE_FINISH:'):]
finish=finish[finish.index('            frame.nextRank = 0;'):finish.index('            g_pChocoboSoundCommand->soundCommand = 0xE4;')]
finish='static void finishRace(void){ struct { int nextRank,unrankedCount,loopDone,racerIndex,sortInner,swapTmp,unrankedRacers[6],unrankedProgress[6]; } frame;\n'+finish+'}\n'

# names and prize strings are stored in the game's own text encoding (ASCII - 0x20)
def text(raw): return ''.join(chr(b+0x20) for b in raw.split(b'\0\0')[0].rstrip(b'\0')) if raw else ''
names_raw=bytes(int(x,16) for x in re.findall(r'0x[0-9a-f]{2}',array(spr,'unsigned char g_ChocoboJockeyNames').split('{',1)[1]))
names=[''.join(chr(b+0x20) for b in names_raw[i*7:i*7+6].split(b'\0')[0]) for i in range(45)]

head=r'''
typedef unsigned int u32;
#define __cdecl
#define DEAD_IN_RETAIL 0
typedef struct { int vx,vy,vz,pad; } VECTOR;
typedef struct { float red,green,blue; } GfxFloatColorAddend;
typedef struct { int unused; } ChocoboRacerEntry;
'''
body=r'''
static_assert(sizeof(ChocoboRacer)==0xA4,"racer layout"); static_assert(sizeof(ChocoboCourseWaypoint)==24,"waypoint layout");
static u32 seed_, calls_;
static int rand(void){ calls_++; seed_=seed_*214013u+2531011u; return (seed_>>16)&0x7fff; }
__attribute__((import_name("sin"))) double js_sin(double); __attribute__((import_name("cos"))) double js_cos(double);
static int fp24;   /* bits rounded to float: 1=sin/cos 2=normalize 4=cross; 0=double, 7=all single, 6=page (fitted to 2 real races) */
static double P(double v,int bit){ return (fp24&bit)?(double)(float)v:v; }
static float radians(int angle){ float deg=angle*0.087890625f; return (float)(deg*0.017453292519944444); }
static int SinFixed(int a){ return (int)P(js_sin(radians(a))*4096.0,1); }
static int CosFixed(int a){ return (int)P(js_cos(radians(a))*4096.0,1); }
static int SqrtToInt(int v){ return (int)__builtin_sqrt((double)v); }
static void NormalizeVectorFixed(VECTOR*in,VECTOR*out){
  float x=in->vx,y=in->vy,z=in->vz; float n=(float)P(P(P((double)x*x,2)+P((double)y*y,2),2)+P((double)z*z,2),2);
  n=(float)__builtin_sqrt((double)n);
  if(n>0.0f){ n=4096.0f/n; out->vx=(int)P((double)x*n,2); out->vy=(int)P((double)y*n,2); out->vz=(int)P((double)z*n,2); }
  else out->vx=out->vy=out->vz=0;
}
static void CrossProductFixed12(VECTOR*a,VECTOR*b,VECTOR*r){
  float ax=a->vx/4096.0f,ay=a->vy/4096.0f,az=a->vz/4096.0f,bx=b->vx/4096.0f,by=b->vy/4096.0f,bz=b->vz/4096.0f;
  float x=(float)P(P((double)ay*bz,4)-P((double)az*by,4),4), y=(float)P(P((double)az*bx,4)-P((double)ax*bz,4),4), z=(float)P(P((double)ax*by,4)-P((double)ay*bx,4),4);
  r->vx=(int)(x*4096.0f); r->vy=(int)(y*4096.0f); r->vz=(int)(z*4096.0f);
}
static struct { int raceClass,racerEnabled,topSpeedLow,topSpeedHigh,baseSpeedLow,baseSpeedHigh,raceAcceleration,raceCooperation,staminaLow,staminaHigh,
  racePersonality,raceChocoboColor,raceIntelligence,chocoboName,chocoboNameTail; } gSavemap;
static struct { int soundCommand,soundArg,soundParam1; } snd, *g_pChocoboSoundCommand=&snd;
#define SoundDispatchCommand(...) ((void)0)
static struct { int segmentTable,racingLineTable; } trk, *g_ChocoboTrackData=&trk;
static ChocoboRacer g_ChocoboRacers[6];
static ChocoboCourseWaypoint wp[1400], *g_pChocoboCourseWaypoints=wp+1;
static int g_ChocoboPlayerRides,g_ChocoboRaceState,g_ChocoboRaceAdvanceEnabled,g_ChocoboRaceTimer,g_ChocoboRacerStepDivisor,g_ChocoboCourseSegmentCount,
  g_ChocoboLateGamePrizesEnabled,g_ChocoboRaceClass,g_ChocoboRaceWinnerIndex,g_ChocoboSkipPromptActive,g_ChocoboDashActiveFlag,g_ChocoboStartTimer,
  g_ChocoboRacerScreenDepth[6],g_ChocoboIconOffsets[16],g_ChocoboTeiohName[2],g_ChocoboBetPrizes[3],g_ChocoboPackedInputLatches;
static ChocoboRacerEntry entries[16], *g_pChocoboRacerTable=entries;
#define INPUT_SQUARE 1
#define INPUT_CROSS 2
#define INPUT_CIRCLE 4
#define INPUT_LEFT 8
#define INPUT_RIGHT 16
#define INPUT_ANY_BUTTON 32
static void Mini_ChocoboRaceApplyTwoRacerEventCodes(int,int,int){}
static void Mini_ChocoboRaceSetCameraModeFromRouteEvent(short,short){}   /* camera only */
static void Mini_ChocoboRaceSetSceneryAnimationStep(short){}
static unsigned char g_ChocoboJockeyNames[328];
static void Mini_ChocoboRaceAdvanceRacerAlongCourse(short);
static void Mini_ChocoboRaceUpdateRacerAnimationAndCollisions(short);
'''
main=r'''
#define EXPORT(n) extern "C" __attribute__((export_name(#n)))
static int out[33];   /* 0..23: name,speed,stamina,jockey; 24..26: prizes; 27..32: places */
EXPORT(out) int*out_ptr(){ return out; }
EXPORT(init) void init(){ for(int i=0;i<45;i++) g_ChocoboJockeyNames[i*7]=i; }
EXPORT(calls) u32 calls(){ return calls_; }
EXPORT(state) u32 state(){ return seed_; }

/* The game never clears the racer array: fields BuildRacers does not set carry into the next race. */
static ChocoboRacer left_[6]; static int carry_;
EXPORT(carry) void carry(int k){ carry_=k; }
static void setup(u32 seed,int cls,int longc,int late){
  if(carry_) __builtin_memcpy(g_ChocoboRacers,left_,sizeof left_); else __builtin_memset(g_ChocoboRacers,0,sizeof g_ChocoboRacers); __builtin_memset(&gSavemap,0,sizeof gSavemap);
  gSavemap.raceClass=g_ChocoboRaceClass=cls; g_ChocoboLateGamePrizesEnabled=late?-1:0;
  g_ChocoboCourseSegmentCount=longc?LONG_N:SHORT_N; trk.segmentTable=longc?LONG_DASH:SHORT_DASH;
  __builtin_memcpy(wp+1,longc?LONG_SEG:SHORT_SEG,g_ChocoboCourseSegmentCount*24);
  trk.racingLineTable=(int)(longc?LONG_LINE:SHORT_LINE);
  g_ChocoboRaceState=g_ChocoboRaceAdvanceEnabled=g_ChocoboRaceTimer=g_ChocoboStartTimer=g_ChocoboDashActiveFlag=0;
  g_ChocoboRacerStepDivisor=cls*2+6; g_ChocoboRaceWinnerIndex=-1;
  for(int i=0;i<6;i++) g_ChocoboRacers[i].lane=i;
  g_ChocoboRacers[0].countdown=30;
  seed_=seed; calls_=0;
  Mini_ChocoboRaceBuildRacers();
}
static void report(){
  for(int k=0;k<6;k++){ ChocoboRacer*c=&g_ChocoboRacers[k];
    out[k*4]=(unsigned char)c->nameText; out[k*4+1]=c->topSpeed/34; out[k*4+2]=c->staminaMax/10; out[k*4+3]=c->mode; }
  for(int i=0;i<3;i++) out[24+i]=g_ChocoboBetPrizes[i];
}
EXPORT(card) void card(u32 seed,int cls,int late){ setup(seed,cls,0,late); Mini_ChocoboRaceBuildBetGrid(); report(); }

/* Runs the whole race. trace[f] = rand() calls used by the end of race frame f. */
static u32 trace[20000]; static int frames, second;
EXPORT(trace) u32*trace_ptr(){ return trace; }
EXPORT(frames) int nframes(){ return frames; }
EXPORT(second) int second_frame(){ return second; }
EXPORT(race) int race(u32 seed,int cls,int longc,int late,int single){
  fp24=single;
  setup(seed,cls,longc,late); Mini_ChocoboRaceBuildBetGrid(); report();
  for(int i=0;i<6;i++){ g_ChocoboRacers[i].stamina<<=1; g_ChocoboRacers[i].staminaMax<<=1; }
  second=-1;
  for(frames=0;frames<20000;){
    Mini_ChocoboRaceRankAndUpdateRacers();
    if(++g_ChocoboStartTimer==60){ g_ChocoboRaceAdvanceEnabled=-1; for(int k=0;k<6;k++) g_ChocoboRacers[k].dashTimer=g_ChocoboRacers[k].hasStartBoost?60:10; }
    g_ChocoboRacers[0].countdown--;
    trace[frames++]=calls_;
    int n=0; for(int k=0;k<6;k++) n+=g_ChocoboRacers[k].place!=0;
    if(n>=2&&second<0) second=frames-1;
    int stopped=1; for(int k=0;k<6;k++) stopped&=g_ChocoboRacers[k].place!=0&&g_ChocoboRacers[k].stepSpeed==0;
    if(stopped||g_ChocoboRaceTimer>3000) break;
  }
  finishRace();
  for(int k=0;k<6;k++) out[27+k]=g_ChocoboRacers[k].place;
  return frames<20000;
}
/* RNG state when the race leaves the screen with Start never pressed: the game starts fading on the first
   frame that begins with the timer over 3000 and exits 16 frames later. */
EXPORT(next) u32 next(u32 seed,int cls,int longc,int late){
  fp24=6; setup(seed,cls,longc,late); Mini_ChocoboRaceBuildBetGrid();
  for(int i=0;i<6;i++){ g_ChocoboRacers[i].stamina<<=1; g_ChocoboRacers[i].staminaMax<<=1; }
  for(int f=0,left=-1;f<20000;f++){
    if(left<0&&g_ChocoboRaceTimer>3000) left=17;
    Mini_ChocoboRaceRankAndUpdateRacers();
    if(++g_ChocoboStartTimer==60){ g_ChocoboRaceAdvanceEnabled=-1; for(int k=0;k<6;k++) g_ChocoboRacers[k].dashTimer=g_ChocoboRacers[k].hasStartBoost?60:10; }
    g_ChocoboRacers[0].countdown--;
    if(left>0&&--left==0) break;
  }
  __builtin_memcpy(left_,g_ChocoboRacers,sizeof left_);
  return seed_;
}
/* Like scan, but walks the random stream one draw at a time from a state (for later races). */
EXPORT(scanDraws) u32 scanDraws(u32 st,u32 count,int cls,int late,int name,int speed,int stamina,int p0,int p1,int p2){
  for(u32 o=0;o<count;o++, st=st*214013u+2531011u){
    setup(st,cls,0,late);
    ChocoboRacer*c=&g_ChocoboRacers[0];
    if((unsigned char)c->nameText!=name||c->topSpeed/34!=speed||c->staminaMax/10!=stamina) continue;
    if(p0>=0||p1>=0||p2>=0){ Mini_ChocoboRaceBuildBetGrid();
      if((p0>=0&&g_ChocoboBetPrizes[0]!=p0)||(p1>=0&&g_ChocoboBetPrizes[1]!=p1)||(p2>=0&&g_ChocoboBetPrizes[2]!=p2)) continue; }
    return o+1;
  }
  return 0;
}
EXPORT(scan) u32 scan(u32 start,u32 count,int cls,int late,int name,int speed,int stamina,int p0,int p1,int p2){
  for(u32 o=0;o<count;o++){
    setup(start+o,cls,0,late);
    ChocoboRacer*c=&g_ChocoboRacers[0];
    if((unsigned char)c->nameText!=name||c->topSpeed/34!=speed||c->staminaMax/10!=stamina) continue;
    if(p0>=0||p1>=0||p2>=0){ Mini_ChocoboRaceBuildBetGrid();
      if((p0>=0&&g_ChocoboBetPrizes[0]!=p0)||(p1>=0&&g_ChocoboBetPrizes[1]!=p1)||(p2>=0&&g_ChocoboBetPrizes[2]!=p2)) continue; }
    return o+1;
  }
  return 0;
}
'''
# track data, identical on PSX and PC, read from chocobo.lgp
lgp=open('chocobo.lgp','rb').read()
for i in range(struct.unpack_from('<I',lgp,12)[0]):
    n,off=struct.unpack_from('<20sI',lgp,16+i*27)
    if n.split(b'\0')[0]==b'chocobo.wat': wat=lgp[off+24:off+24+struct.unpack_from('<I',lgp,off+20)[0]]
tracks=''
for nm,pos,n,dash in (('LONG',0,1181,990),('SHORT',0x9e078,945,800)):
    seg=wat[pos+2:pos+2+n*24]; line=wat[pos+2+n*24+6:pos+2+n*24+6+n*8]
    tracks+='static const unsigned char %s_SEG[]={%s};\nstatic unsigned char %s_LINE[]={%s};\n'%(nm,','.join(map(str,seg)),nm,','.join(map(str,line)))
    tracks+='#define %s_N %d\n#define %s_DASH %d\n'%(nm,n,nm,dash)
tables=''.join(array(spr,'struct ChocoboBetSlot g_ChocoboBetChoiceTable%d['%i) for i in range(4))
parts=[head,enums,struct_('ChocoboRacer'),struct_('ChocoboCourseWaypoint'),struct_('ChocoboWatPoint'),struct_('ChocoboBetSlot'),struct_('ChocoboClassStats'),
 body,array(upd,'ChocoboClassStats g_ChocoboClassStats[4]'),tables,'static struct ChocoboBetSlot *g_pChocoboBetTableBase;',
 array(spr,'short g_ChocoboArcTanTable[8192]'),func(ang,'Mini_ChocoboHeadingFromXZ'),tracks,build,coll,adv,rank,prize,finish,main]
open('choco_web/pc_gen.cpp','w').write('\n'.join(parts))
clang='/opt/homebrew/opt/llvm/bin/clang++'
ld=glob.glob(os.path.expanduser('~/.rustup/toolchains/*/lib/rustlib/*/bin/rust-lld'))[0]
r=subprocess.run([clang,'--target=wasm32','-O2','-nostdlib','-fwrapv','-fno-strict-aliasing','-ffp-contract=off','-fno-exceptions','-mbulk-memory','-w',
  '-ferror-limit=30','-c','choco_web/pc_gen.cpp','-o','choco_web/pc.o'])
r.check_returncode()
subprocess.run([ld,'-flavor','wasm','--no-entry','--allow-undefined','choco_web/pc.o','-o','choco_web/pc.wasm'],check=True)
os.remove('choco_web/pc.o')
# prize strings: 16-byte records in the same text encoding
pr=re.findall(r'0x[0-9a-f]{2}',spr[:spr.index('unsigned char g_ChocoboJockeyNames')])
blob=bytes(int(x,16) for x in pr)
start=blob.index(bytes(ord(c)-0x20 for c in 'Sprint'))
prizes=[''.join(chr((b+0x20)&0xff) for b in blob[start+i*16:start+i*16+16].split(b'\xff')[0]) for i in range(24)]
json.dump({'names':names,'prizes':prizes},open('choco_web/pc_text.json','w'))
print('names',names); print('prizes',prizes)

import base64
html=open('choco_web/template_pc.html').read()
html=html.replace('__NAMES__',json.dumps(names)).replace('__PRIZES__',json.dumps(prizes)).replace('__WASM__',base64.b64encode(open('choco_web/pc.wasm','rb').read()).decode())
open('choco_web/chocobo_pc.html','w').write(html); print(len(html),'bytes -> choco_web/chocobo_pc.html')

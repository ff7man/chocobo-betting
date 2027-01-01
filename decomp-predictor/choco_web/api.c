/* Browser entry points, appended after the decompiled race code by build_web.py. */
static void pack(int*t){ int n=t[0]; u8*p=(u8*)t+4; for(int i=0;i<n*4;i++) p[i]=(u8)t[1+i]; }
#define EXPORT(n) __attribute__((export_name(#n)))
/* 0..23: name,speed,stamina,jockey per racer; 24..26: prizes; 27..32: finishing places */
static int out[33];
EXPORT(out) int *out_ptr(void){ return out; }

EXPORT(init) void init(void){
  pack(PD_800B22D0); pack(PD_800B232C); pack(PD_800B2380); pack(PD_800B23C0);
  for(int i=0;i<43;i++) D_800B256C[i][0]=i;   /* store the name index instead of text */
}

static void setup(u32 seed,int cls,int late){
  __builtin_memset(D_800B75CC,0,sizeof D_800B75CC); __builtin_memset(&Savemap,0,sizeof Savemap);
  Savemap.memory_bank_3[23]=cls; D_800F5098=cls; D_800B747C=late?-1:0;
  trk.count=SHORT_N; trk.unk4=SHORT_U4; D_800B74FC=trk.count;
  __builtin_memcpy(segbuf+1,SHORT_SEG,trk.count*24); D_800B7500=segbuf+1; LINE=SHORT_LINE;
  D_800B7A64=D_800F5040=D_800F5048=D_800B753C=D_800B733C=0; D_800B75CC[0].unk94=30;
  for(int i=0;i<6;i++) D_800B75CC[i].unk92=i;
  seed_=seed; func_800A34A8(); ChocoboSetPrizeTable();
}

static void report(void){
  for(int k=0;k<6;k++){ ChocoboRacer*c=(ChocoboRacer*)&D_800B75CC[k];
    out[k*4]=(u8)c->unk88[0]; out[k*4+1]=c->unk58/34; out[k*4+2]=c->unk68/10; out[k*4+3]=c->unk6; }
  for(int i=0;i<3;i++) out[24+i]=D_800B745C[i];
}

EXPORT(card) void card(u32 seed,int cls,int late){ setup(seed,cls,late); report(); }

/* Returns 1 if the race finished; places are left in out[27..32]. */
EXPORT(race) int race(u32 seed,int cls,int longc,int late){
  setup(seed,cls,late); report();
  trk.count=longc?LONG_N:SHORT_N; trk.unk4=longc?LONG_U4:SHORT_U4; D_800B74FC=trk.count;
  if(longc){
    /* setup reads the track, so redo it with the long one loaded */
    __builtin_memset(D_800B75CC,0,sizeof D_800B75CC);
    __builtin_memcpy(segbuf+1,LONG_SEG,trk.count*24); LINE=LONG_LINE;
    D_800B75CC[0].unk94=30; for(int i=0;i<6;i++) D_800B75CC[i].unk92=i;
    seed_=seed; func_800A34A8(); ChocoboSetPrizeTable();
  }
  for(int k=0;k<6;k++){ D_800B75CC[k].unk68*=2; D_800B75CC[k].unk6C*=2; }
  for(int f=0;f<20000;f++){
    ChocoboUpdateRanking();
    if(++D_800F5040==60){ D_800B7A64=-1; for(int k=0;k<6;k++){ ChocoboRacer*c=(ChocoboRacer*)&D_800B75CC[k]; c->unk48=c->unkA0?60:10; } }
    D_800B75CC[0].unk94--;
    int done=0; for(int k=0;k<6;k++) if(D_800B75CC[k].unk70==6) done=1;
    if(done){ for(int k=0;k<6;k++) out[27+k]=D_800B75CC[k].unk70; return 1; }
  }
  return 0;
}

/* Search seeds [start,start+count) for chocobo #1 and the prizes. Negative prize = any.
   Returns offset+1 of the first match, or 0. */
EXPORT(scan) u32 scan(u32 start,u32 count,int cls,int late,int name,int speed,int stamina,int p0,int p1,int p2){
  for(u32 o=0;o<count;o++){
    setup(start+o,cls,late);
    ChocoboRacer*c=(ChocoboRacer*)&D_800B75CC[0];
    if((u8)c->unk88[0]!=name || c->unk58/34!=speed || c->unk68/10!=stamina) continue;
    if((p0>=0&&D_800B745C[0]!=p0)||(p1>=0&&D_800B745C[1]!=p1)||(p2>=0&&D_800B745C[2]!=p2)) continue;
    return o+1;
  }
  return 0;
}

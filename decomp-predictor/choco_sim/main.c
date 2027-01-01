/* Prize tables are {count, then 4-byte entries}. */
static void pack(int*t){ int n=t[0]; u8*p=(u8*)t+4; for(int i=0;i<n*4;i++) p[i]=(u8)t[1+i]; }
static int run(u32 seed,int cls,int longc,int late){
  memset(D_800B75CC,0,sizeof D_800B75CC); memset(&Savemap,0,sizeof Savemap);
  Savemap.memory_bank_3[23]=cls; D_800F5098=cls; D_800B747C=late?-1:0;
  trk.count=longc?LONG_N:SHORT_N; trk.unk4=longc?LONG_U4:SHORT_U4; D_800B74FC=trk.count;
  memcpy(segbuf+1,longc?LONG_SEG:SHORT_SEG,trk.count*24); D_800B7500=segbuf+1; LINE=longc?LONG_LINE:SHORT_LINE;
  D_800B7A64=D_800F5040=D_800F5048=D_800B753C=D_800B733C=0; D_800B75CC[0].unk94=30;
  for(int i=0;i<6;i++){ D_800B75CC[i].unk92=i; }
  seed_=seed; func_800A34A8(); ChocoboSetPrizeTable();
  for(int k=0;k<6;k++){ D_800B75CC[k].unk68*=2; D_800B75CC[k].unk6C*=2; }
  for(int f=0;f<20000;f++){
    ChocoboUpdateRanking();
    if(++D_800F5040==60){ D_800B7A64=-1; for(int k=0;k<6;k++){ ChocoboRacer*c=(ChocoboRacer*)&D_800B75CC[k]; c->unk48=c->unkA0?60:10; } }
    D_800B75CC[0].unk94--;
    int done=0; for(int k=0;k<6;k++) if(D_800B75CC[k].unk70==6) done=1;
    if(done) return f;
  }
  return -1;
}
int main(void){ pack(PD_800B22D0); pack(PD_800B232C); pack(PD_800B2380); pack(PD_800B23C0);
  unsigned seed; int cls,longc,late;
  while(scanf("%u %d %d %d",&seed,&cls,&longc,&late)==4){
    run(seed,cls,longc,late);
    for(int k=0;k<6;k++) printf("%d,%d ",D_800B75CC[k].unk58,D_800B75CC[k].unk70); printf("\n"); }
  return 0; }

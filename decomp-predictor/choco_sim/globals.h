static u32 seed_; static int my_rand(void){ seed_=seed_*1103515245u+12345u; return (seed_>>16)&0x7fff; }
#define rand my_rand
/* PSX libgte routines, transcribed from SCUS_941.63 */
static int lzc(s32 v){ u32 u=v<0?~v:v; return u?__builtin_clz(u):32; }
static s32 SquareRoot0(s32 a){ int l=lzc(a); if(l==32) return 0; int e=l&~1,sh=(31-e)>>1;
  s32 i=(e>=24)?(s32)((u32)a<<(e-24)):a>>(24-e); return (s32)((u32)(s32)SQRT[i-64]<<sh)>>12; }
static void VectorNormal(VECTOR*in,VECTOR*out){ s32 x=(s16)in->vx,y=(s16)in->vy,z=(s16)in->vz;
  s32 s=(s32)((u32)(x*x)+(u32)(y*y)+(u32)(z*z)); int e=lzc(s)&~1,sh=(31-e)>>1;
  s32 i=(e>=24)?(s32)((u32)s<<(e-24)):s>>(24-e); s32 f=(i>=64&&i<256)?NORM[i-64]:0;
  out->vx=(x*f)>>sh; out->vy=(y*f)>>sh; out->vz=(z*f)>>sh; }
static void OuterProduct12(VECTOR*a,VECTOR*b,VECTOR*o){ s32 d1=(s16)a->vx,d2=(s16)a->vy,d3=(s16)a->vz,x=(s16)b->vx,y=(s16)b->vy,z=(s16)b->vz;
  o->vx=(s32)(((long long)d2*z-(long long)d3*y)>>12); o->vy=(s32)(((long long)d3*x-(long long)d1*z)>>12); o->vz=(s32)(((long long)d1*y-(long long)d2*x)>>12); }
static s32 sin_(s32 a){ if(a<=0x800) return a<=0x400?RSIN[a]:RSIN[0x800-a]; return a<=0xC00?-RSIN[a-0x800]:-RSIN[0x1000-a]; }
static s32 rsin(s32 a){ return a<0?-sin_(-a&0xfff):sin_(a&0xfff); }
static s32 rcos(s32 a){ return rsin((a<0?-a:a)+0x400); }
static struct { u8 memory_bank_3[256]; } Savemap;
static Chocobo D_800B75CC[NUM_CHOCOBO+1];
static ChocoboTrackSegment segbuf[1400], *D_800B7500; static const u8 *LINE;
static struct { s32 count,unk4; } trk, *D_800F5084=&trk;
static s32 D_800B74FC,D_800B7A48,D_800B7A64,D_800F5040,D_800F5044,D_800F5048,D_800F5050=6,D_800B733C,D_800B7534,D_800B753C,D_800B7594,D_800B7478,D_800B747C,D_800F5098,D_800B75B4[6];
static struct { int opcode; long params[6]; } g_AkaoCmd; static void AkaoExec(void){}
static u8 D_80077F64[2][0x4000];
#define g_AkaoCmd g_AkaoCmd
static u8 D_800B256C[43][8];
static void ChocoboQueueEvent(s16 id,s16 r){} static void ChocoboSetNodeStep(s16 n){}
typedef struct { ChocoboPrize*entries; } ChocoboPrizePtr; static ChocoboPrizePtr ptab,*D_800B7458=&ptab; static s32 D_800B745C[3];
#define D_800B22D0 (*(ChocoboPrize*)PD_800B22D0)
#define D_800B232C (*(ChocoboPrize*)PD_800B232C)
#define D_800B2380 (*(ChocoboPrize*)PD_800B2380)
#define D_800B23C0 (*(ChocoboPrize*)PD_800B23C0)
void ChocoboUpdateRacer(s32 id); void func_800A500C(s16 id);

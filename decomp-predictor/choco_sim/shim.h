#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef signed char s8; typedef unsigned char u8; typedef short s16; typedef unsigned short u16;
typedef int s32; typedef unsigned int u32;
typedef struct { s16 vx,vy,vz,pad; } SVECTOR;
typedef struct { s32 vx,vy,vz,pad; } VECTOR;
#define NUM_CHOCOBO 6
typedef struct { SVECTOR p0,p1; u8 unk10,prop,unk12; s8 unk13; u8 r,g,b,flags; } ChocoboTrackSegment;
typedef struct { u8 strIndex,unk1,unk2,unk3; } ChocoboPrize;
typedef unsigned long u_long;

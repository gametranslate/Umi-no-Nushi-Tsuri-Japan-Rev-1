#include "snes9x.h"
#include "memmap.h"
#include "ppu.h"
#include "dma.h"
#include "gt.h"
#include <stdio.h>
#define EX __attribute__((visibility("default")))
extern "C" {
EX uint32_t gt_flags=0;            // 1 ring 2 romread map 4 rwatch 8 wwatch 16 dma 32 file trace 64 exec watch
EX uint32_t gt_readpc[0x800000];   // by cpu addr>>0 (bank<<16|addr) & 7fffff, value lastpc|0x80000000
EX uint32_t gt_execd[0x800000];
EX uint32_t gt_rw[16][2]; EX uint32_t gt_ww[16][2]; EX uint32_t gt_xw[16];
EX int gt_nrw=0,gt_nww=0,gt_nxw=0;
typedef struct {uint32_t type,addr,val,pc,frame; uint16_t a,x,y,s,d; uint8_t db,p; uint8_t stk[24];} Ev;
EX Ev gt_ev[1<<18]; EX uint32_t gt_nev=0; EX uint32_t gt_frame=0;
EX Ev gt_ring[4096]; EX uint32_t gt_nring=0;
static FILE*tf=0;
EX void gt_trace(const char*fn){ if(tf)fclose(tf); tf=fn&&*fn?fopen(fn,"wb"):0;}
static void fill(Ev*e,int t,uint32_t a,uint32_t v){ S9xPackStatus();
 e->type=t;e->addr=a;e->val=v;e->pc=Registers.PBPC;e->frame=gt_frame;e->a=Registers.A.W;e->x=Registers.X.W;e->y=Registers.Y.W;e->s=Registers.S.W;e->d=Registers.D.W;e->db=Registers.DB;e->p=Registers.PL;
 for(int i=0;i<24;i++)e->stk[i]=Memory.RAM[(Registers.S.W+1+i)&0x1fff];}
static void log(int t,uint32_t a,uint32_t v){ if(gt_nev<(1<<18)) fill(&gt_ev[gt_nev++],t,a,v);}
static uint32_t canon(uint32_t a){ a&=0xffffff; uint32_t b=a>>16,o=a&0xffff; if(o<0x2000&&(b&0x7f)<0x40) return 0x7e0000|o; return a;}
void gt_rd(uint32_t a,int n){ 
 if(gt_flags&2){ gt_readpc[a&0x7fffff]=Registers.PBPC|0x80000000; if(n==2) gt_readpc[(a+1)&0x7fffff]=Registers.PBPC|0x80000000;}
 if(gt_flags&4){ uint32_t c=canon(a); for(int i=0;i<gt_nrw;i++) if(c<=gt_rw[i][1]&&c+n>gt_rw[i][0]){log(n==2?2:1,c,0);break;}}}
void gt_wr(uint32_t a,uint32_t v,int n){ uint32_t c=canon(a); for(int i=0;i<gt_nww;i++) if(c<=gt_ww[i][1]&&c+n>gt_ww[i][0]){log(n==2?4:3,c,v);break;}}
void gt_ex(){ 
 if(gt_flags&2) gt_execd[Registers.PBPC&0x7fffff]++;
 if(gt_flags&1) fill(&gt_ring[gt_nring++&4095],0,0,0);
 if(gt_flags&64) for(int i=0;i<gt_nxw;i++) if(gt_xw[i]==(Registers.PBPC&0xffffff)){log(5,Registers.PBPC,0);break;}
 if((gt_flags&32)&&tf){Ev e; fill(&e,0,0,0); fwrite(&e,sizeof e,1,tf);} }
void gt_dma(int ch){ SDMA*d=&DMA[ch]; if(gt_nev<(1<<18)){Ev*e=&gt_ev[gt_nev]; fill(e,6,(d->ABank<<16)|d->AAddress,d->TransferBytes?d->TransferBytes:0x10000); e->a=d->BAddress; e->x=PPU.VMA.Address; e->y=PPU.WRAM&0xffff; e->d=(PPU.WRAM>>16)|(d->AAddressFixed?0x100:0); gt_nev++;} }
EX void gt_state(uint8_t*o){ // cgram 512, oam 544, regs 64
 for(int i=0;i<256;i++){o[i*2]=PPU.CGDATA[i];o[i*2+1]=PPU.CGDATA[i]>>8;}
 memcpy(o+512,PPU.OAMData,544); memcpy(o+1056,Memory.FillRAM+0x2100,64);}
EX uint8_t* gt_rom(){return Memory.ROM;}
}

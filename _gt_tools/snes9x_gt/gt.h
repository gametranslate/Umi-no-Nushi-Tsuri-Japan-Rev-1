#ifndef GT_H
#define GT_H
#include <stdint.h>
extern "C" { extern uint32_t gt_flags; void gt_rd(uint32_t a,int n); void gt_wr(uint32_t a,uint32_t v,int n); void gt_ex(); void gt_dma(int ch);}
#endif

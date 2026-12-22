#include <stdint.h>
#include <stdio.h>
#include <assert.h>
static uint32_t obj[0x4000/4],info[0x200/4];
static uint8_t marker[21360];
extern int branch27(void*,int*,int);
int main(void){
 assert((uintptr_t)marker<UINT32_MAX && (uintptr_t)info<UINT32_MAX);
 obj[0x3ea0/4]=(uintptr_t)info;
 info[0x194/4]=sizeof marker;
 info[0x188/4]=(uintptr_t)marker;
 int cases[]={-1,0,1,676,10680,21359,21360};
 for(int i=0;i<7;i++){
  int k=cases[i];marker[2378]=0;
  int ok=branch27(obj,&k,2378);
  printf("%d %d %d\n",k,ok,marker[2378]);
  assert(ok==(k>0 && k<21360));
 }
 return 0;
}

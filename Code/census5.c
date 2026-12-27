/* Exhaustive census of binary tables with m <= 5 fields, unit costs.  H. Hamam, MIT.
   A table is a set of rows, stored as a 32-bit mask over the cube {0,1}^m.
   One representative is solved per orbit of the 2^m m! symmetries (field order and
   complementing a field), and counted with its orbit size.
   gcc -O3 -march=native census5.c -o census5 && ./census5 5                        */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint32_t u32; typedef uint64_t u64;
static const u32 LOW[5]={0x55555555u,0x33333333u,0x0F0F0F0Fu,0x00FF00FFu,0x0000FFFFu};
static int M; static u32 FULL;
#define many(x) ((x)&((x)-1))
static inline int separates(u32 a,int J){           /* no two rows agree on J */
  for(int f=0;f<M;f++) if(!(J>>f&1)){u32 lo=a&LOW[f],hi=(a>>(1<<f))&LOW[f]; if(lo&hi)return 0; a=lo|hi;}
  return 1;}
/* can every batch in the product of S[0..b-1] be identified with q further requests? */
static int win(const u32*S,int b,int q,int used){
  u32 T[8];int k=0; for(int i=0;i<b;i++) if(many(S[i]))T[k++]=S[i];
  if(!k)return 1; if(!q)return 0;
  for(int f=0;f<M;f++) if(!(used>>f&1)){
    u32 L=LOW[f]&FULL; int ok=1;
    if(q==1){for(int i=0;i<k&&ok;i++) if(many(T[i]&L)||many(T[i]&~L))ok=0; if(ok)return 1; continue;}
    for(int v=0;v<1<<k&&ok;v++){u32 C[8];
      int bad=0; for(int i=0;i<k;i++){C[i]=(v>>i&1)?T[i]&~L:T[i]&L; if(!C[i]){bad=1;break;}}
      if(!bad)ok=win(C,k,q-1,used|1<<f);}
    if(ok)return 1;}
  return 0;}
static inline u32 flip(u32 x,int f){return ((x&LOW[f])<<(1<<f))|((x>>(1<<f))&LOW[f]);}
static inline u32 swapf(u32 x,int f){               /* exchange fields f and f+1 */
  u32 keep=~((LOW[f+1]&~LOW[f])|((~LOW[f+1])&LOW[f])); int s=1<<f;
  u32 a=x&LOW[f+1]&~LOW[f], b=x&~LOW[f+1]&LOW[f]; return (x&keep)|(a<<s)|(b>>s);}
int main(int c,char**v){
  M=c>1?atoi(v[1]):5; FULL=M==5?0xFFFFFFFFu:((1u<<(1<<M))-1);
  u64 N=1ull<<(1<<M); u64*seen=calloc((N+63)/64,8); static u64 H[6][6][10],O[6][6][10]; u64 orbits=0;
  u32 ex[6][10]={{0}};
  int perm=1; for(int i=2;i<=M;i++)perm*=i;
  /* adjacent transpositions visiting all orders (Steinhaus-Johnson-Trotter) */
  int tr[120],nt=0,p[5],dir[5]; for(int i=0;i<M;i++){p[i]=i;dir[i]=-1;}
  while(nt<perm-1){int best=-1,at=0; for(int i=0;i<M;i++){int j=i+dir[p[i]]; if(j>=0&&j<M&&p[j]<p[i]&&p[i]>best){best=p[i];at=i;}}
    int j=at+dir[best]; tr[nt++]=at<j?at:j; int t=p[at];p[at]=p[j];p[j]=t; for(int k=best+1;k<M;k++)dir[k]=-dir[k];}
  for(u64 w=0;w<(N+63)/64;w++) while(~seen[w]){
    u64 x=w*64+__builtin_ctzll(~seen[w]); if(x>=N)break;
    u32 y=(u32)x; u64 size=0;
    for(int t=0;;t++){ for(int g=1;g<=1<<M;g++){ if(!(seen[y>>6]>>(y&63)&1)){seen[y>>6]|=1ull<<(y&63);size++;}
        if(g<1<<M) y=flip(y,__builtin_ctz(g)); else y=flip(y,M-1);}
      if(t==nt)break; y=swapf(y,tr[t]);}
    int n=__builtin_popcount((u32)x); if(n<2)continue; orbits++;
    int D=M; for(int J=0;J<1<<M;J++){int s=__builtin_popcount(J); if(s<D&&separates((u32)x,J))D=s;}
    u32 S[8]; for(int i=0;i<8;i++)S[i]=(u32)x;
    int A=1; while(A<D&&!win(S,1,A,0))A++;
    int b=1; if(A<D) for(b=2;b<8&&win(S,b,D-1,0);b++);
    H[D][A][b]+=size; O[D][A][b]++; if(!ex[D][b]||n<__builtin_popcount(ex[D][b]))ex[D][b]=(u32)x;}
  u64 tot=0; printf("fields,D,A1,threshold,tables,orbits\n");
  for(int D=1;D<=M;D++)for(int A=1;A<=D;A++)for(int b=1;b<9;b++)if(H[D][A][b]){tot+=H[D][A][b];
    printf("%d,%d,%d,%d,%llu,%llu\n",M,D,A,b,(unsigned long long)H[D][A][b],(unsigned long long)O[D][A][b]);}
  fprintf(stderr,"tables %llu orbits %llu\n",(unsigned long long)tot,(unsigned long long)orbits);
  for(int D=3;D<=M;D++)for(int b=2;b<9;b++)if(ex[D][b])fprintf(stderr,"smallest found: m=%d D=%d threshold=%d rows=%08x (%d rows)\n",M,D,b,ex[D][b],__builtin_popcount(ex[D][b]));
  return 0;}

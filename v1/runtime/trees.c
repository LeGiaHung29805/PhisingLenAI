/* Optional, replay-only. Packed PLA1 forest. No I/O or pointers retained across calls. */
#include <stdint.h>
#pragma pack(push,1)
typedef struct { int32_t left, right, feature; double value; } Node;
#pragma pack(pop)
_Static_assert(sizeof(Node)==20, "PLA1 layout");
typedef struct { int32_t node; uint32_t u,v,depth; } Path;
enum { WIDTH=28, LIMIT=256 };
#define API __declspec(dllexport) int

API traverse(const Node *nodes, int count, const int32_t *roots, int n,
             const double *x, double *scores) {
    for(int t=0;t<n;t++) {
        int i=roots[t], depth=0;
        for(;;) {
            if(i<0 || i>=count || depth++>LIMIT)return 1;
            const Node *p=nodes+i;
            int f=p->feature;
            if(f==-1){scores[t]=p->value;break;}
            if((unsigned)f>=WIDTH)return 1;
            i=x[f]<=p->value?p->left:p->right;
        }
    }
    return 0;
}

/* Exact interventional contributions for one reference. A repeated feature
   follows the assignment already made on the path. Only disagreements fork. */
API terms(const Node *nodes,int count,const int32_t *roots,int n,const double *x,
          const double *base,const double *weights,double *out) {
    Path stack[LIMIT+2];
    int seen=0;
    for(int t=0;t<n;t++) {
        stack[0]=(Path){roots[t],0,0,0};
        int top=1;
        while(top) {
            Path path=stack[--top];
            if(path.node<0 || path.node>=count || path.depth>LIMIT || ++seen>count)return 1;
            const Node *p=nodes+path.node;
            int f=p->feature;
            if(f==-1){
                const int a=__builtin_popcount(path.u), b=__builtin_popcount(path.v);
                const double pos=p->value*weights[a*(WIDTH+1)+b];
                const double neg=p->value*weights[b*(WIDTH+1)+a];
                for(unsigned i=path.u;i;i&=i-1)out[__builtin_ctz(i)]+=pos;
                for(unsigned i=path.v;i;i&=i-1)out[__builtin_ctz(i)]-=neg;
                continue;
            }
            if((unsigned)f>=WIDTH || top>LIMIT)return 1;
            const uint32_t mask=1u<<f;
            const int sample=x[f]<=p->value?p->left:p->right;
            const int ref=base[f]<=p->value?p->left:p->right;
            if(sample==ref) {
                stack[top++]=(Path){sample,path.u,path.v,path.depth+1};
                continue;
            }
            if(!(path.u&mask))stack[top++]=(Path){ref,path.u,path.v|mask,path.depth+1};
            if(!(path.v&mask))stack[top++]=(Path){sample,path.u|mask,path.v,path.depth+1};
        }
    }
    return 0;
}

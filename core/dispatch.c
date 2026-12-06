#include <stdio.h>
#include <limits.h>
#define N 24
#define MAX 256
typedef struct { int to, time, km, next; } Edge;
static Edge edges[160];
static int head[N], count, heap[MAX], severity[MAX], size;
static void edge(int a,int b,int t,int km){
    edges[count]=(Edge){b,t,km,head[a]}; head[a]=count++;
}
static int ahead(int a,int b){return severity[a]>severity[b] || (severity[a]==severity[b] && a<b);}
static void push(int id){
    int i=++size;
    while(i>1 && ahead(id,heap[i/2])){heap[i]=heap[i/2]; i/=2;}
    heap[i]=id;
}
static int pop(void){
    int top=heap[1], last=heap[size--], i=1;
    while(2*i<=size){
        int j=2*i;
        if(j<size && ahead(heap[j+1],heap[j])) j++;
        if(!ahead(heap[j],last)) break;
        heap[i]=heap[j]; i=j;
    }
    heap[i]=last; return top;
}
/* Search outward from the destination on two-way roads. */
static void route(int dst,int distance,int cost[],int parent[]){
    int used[N]={0};
    for(int i=0;i<N;i++){cost[i]=INT_MAX;parent[i]=-1;}
    cost[dst]=0;
    for(int k=0;k<N;k++){
        int u=-1;
        for(int i=0;i<N;i++) if(!used[i] && cost[i]<INT_MAX && (u<0 || cost[i]<cost[u])) u=i;
        if(u<0) break;
        used[u]=1;
        for(int e=head[u];e>=0;e=edges[e].next){
            Edge r=edges[e]; int c=cost[u]+(distance?r.km:r.time);
            if(c<cost[r.to]){cost[r.to]=c;parent[r.to]=u;}
        }
    }
}
int main(void){
    int roads,vehicles,calls,fifo,distance,loc[12],type[12],dst[MAX],need[MAX];
    if(scanf("%d%d%d%d%d",&roads,&vehicles,&calls,&fifo,&distance)!=5 || roads>80 || vehicles>12 || calls>=MAX) return 1;
    for(int i=0;i<N;i++) head[i]=-1;
    for(int i=0;i<roads;i++){
        int a,b,t,k;if(scanf("%d%d%d%d",&a,&b,&t,&k)!=4 || a<0 || b<0 || a>=N || b>=N)return 1;
        if(t>0){edge(a,b,t,k);edge(b,a,t,k);}
    }
    for(int i=0;i<vehicles;i++) if(scanf("%d%d",&loc[i],&type[i])!=2 || loc[i]<0 || loc[i]>=N)return 1;
    for(int i=0;i<calls;i++){
        if(scanf("%d%d%d",&dst[i],&need[i],&severity[i])!=3 || dst[i]<0 || dst[i]>=N)return 1;
        if(fifo) severity[i]=0;
        push(i);
    }
    for(int i=1;i<=size;i++)printf("%d ",heap[i]);
    puts("");
    while(size){
        int id=pop(),cost[N],parent[N],best=-1;
        route(dst[id],distance,cost,parent);
        for(int i=0;i<vehicles;i++)if(type[i]==need[id] && cost[loc[i]]<INT_MAX && (best<0 || cost[loc[i]]<cost[loc[best]]))best=i;
        if(best>=0){
            printf("%d %d",id,best);
            for(int u=loc[best];u>=0;u=parent[u])printf(" %d",u);
            puts("");return 0;
        }
    }
    puts("-1");
}

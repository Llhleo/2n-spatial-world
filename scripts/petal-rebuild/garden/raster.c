#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <float.h>
#define CL(a,l,h) fmin(h,fmax(l,a))
void draw(int s, uint8_t *out, uint8_t *mm, int nt, int *tri, float *p, float *n, float *uv, int W,int H,uint8_t *tex){
 float *depth=malloc((size_t)s*s*sizeof(float));for(int i=0;i<s*s;i++)depth[i]=-FLT_MAX;
 for(int f=0;f<nt;f++){
 int a=tri[3*f],b=tri[3*f+1],c=tri[3*f+2];float*pa=p+3*a,*pb=p+3*b,*pc=p+3*c;float d=(pb[1]-pc[1])*(pa[0]-pc[0])+(pc[0]-pb[0])*(pa[1]-pc[1]);if(fabsf(d)<0.0000001)continue;
 int x0=CL(floorf(fminf(pa[0],fminf(pb[0],pc[0]))),0,s-1),x1=CL(ceilf(fmaxf(pa[0],fmaxf(pb[0],pc[0]))),0,s-1);
 int y0=CL(floorf(fminf(pa[1],fminf(pb[1],pc[1]))),0,s-1),y1=CL(ceilf(fmaxf(pa[1],fmaxf(pb[1],pc[1]))),0,s-1);
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 float w0=((pb[1]-pc[1])*(x+.5f-pc[0])+(pc[0]-pb[0])*(y+.5f-pc[1]))/d;
 float w1=((pc[1]-pa[1])*(x+.5f-pc[0])+(pa[0]-pc[0])*(y+.5f-pc[1]))/d,w2=1-w1-w0;
 if(fminf(w0,fminf(w1,w2)) < -.00001)continue;
 float z=w0*pa[2]+w1*pb[2]+w2*pc[2];int id=y*s+x;if(z<depth[id])continue;depth[id]=z;
 float N[3],norm=0;for(int j=0;j<3;j++){N[j]=w0*n[3*a+j]+w1*n[3*b+j]+w2*n[3*c+j];norm+=N[j]*N[j];}norm=sqrtf(fmaxf(norm,1e-10));for(int j=0;j<3;j++)N[j]/=norm;
 float light=.65+.40*fmaxf(0,(-.43*N[0]+.57*N[1]+.70*N[2]))+.055*fmaxf(0,(.65*N[0]-.45*N[2]));
 float spec=9*powf(fmaxf(0,-.24*N[0]+.31*N[1]+.92*N[2]),22);
 
#ifdef ALBEDO_ONLY
light=1;spec=0;
#endif
 float u=w0*uv[2*a]+w1*uv[2*b]+w2*uv[2*c],v=w0*uv[2*a+1]+w1*uv[2*b+1]+w2*uv[2*c+1];int tx=CL(floorf(u*W),0,W-1),ty=CL(floorf(v*H),0,H-1);for(int j=0;j<3;j++)out[id*3+j]=CL(light*tex[3*(ty*W+tx)+j]+spec,0,255);mm[id]=255;
 }}
 free(depth);
}

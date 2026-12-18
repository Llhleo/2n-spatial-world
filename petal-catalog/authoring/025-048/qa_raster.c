#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#define CLIP(x,mi,ma) fmin(ma,fmax(mi,x))
void draw(int W,int n,int ntri,float *p,uint32_t *tr,float *uv,uint8_t *tex,int tw,int th,uint8_t *out, float* fac,int opaque){
 float *zbuf=malloc(W*W*sizeof(float));for(int i=0;i<W*W;i++) zbuf[i]=-1.e30;
 for(int i=0;i<ntri;i++){uint32_t ia=tr[i*3],ib=tr[i*3+1],ic=tr[i*3+2];float *a=p+ia*3,*b=p+ib*3,*c=p+ic*3;float dx=b[0]-a[0],dy=b[1]-a[1],dx2=c[0]-a[0],dy2=c[1]-a[1],ar=dx*dy2-dy*dx2;
 if(ar>=-1.e-10) continue;
 for(int y=fmax(0,floor(fmin(a[1],fmin(b[1],c[1]))));y<=fmin(W-1,ceil(fmax(a[1],fmax(b[1],c[1]))));y++)
 for(int x=fmax(0,floor(fmin(a[0],fmin(b[0],c[0]))));x<=fmin(W-1,ceil(fmax(a[0],fmax(b[0],c[0]))));x++){
 float sx=x+.5f-a[0],sy=y+.5f-a[1],w1=(sx*dy2-sy*dx2)/ar,w2=(dx*sy-dy*sx)/ar,w0=1.f-w1-w2;if(w0<0||w1<0||w2<0)continue;
 float z=w0*a[2]+w1*b[2]+w2*c[2];int k=y*W+x;if(z<=zbuf[k])continue;zbuf[k]=z;
 float tu=CLIP((w0*uv[ia*2]+w1*uv[ib*2]+w2*uv[ic*2])*tw-.5f,0,tw-1),tv=CLIP((w0*uv[ia*2+1]+w1*uv[ib*2+1]+w2*uv[ic*2+1])*th-.5f,0,th-1);
 int xx=(int)tu,yy=(int)tv,xx2=fmin(xx+1,tw-1),yy2=fmin(yy+1,th-1);float ax=tu-xx,ay=tv-yy;
 for(int j=0;j<4;j++)out[4*k+j]= opaque&&j==3?255:lrint(fac[j]*((1-ax)*(1-ay)*tex[4*(yy*tw+xx)+j]+ax*(1-ay)*tex[4*(yy*tw+xx2)+j]+(1-ax)*ay*tex[4*(yy2*tw+xx)+j]+ax*ay*tex[4*(yy2*tw+xx2)+j]));
 }}free(zbuf);
}

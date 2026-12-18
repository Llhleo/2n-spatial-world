/* Tiny orthographic reference renderer, same per-pixel barycentric/depth/light
   equations for both GLBs; UV=glTF coordinates, opaque and backface culled. */
#include <algorithm>
#include <cmath>
#include <vector>
extern "C" void shade(int S,int F,const int *f,const float *v,const unsigned char *tex,int w,int h,unsigned char *image,unsigned char *mask) {
 std::vector<float> z(S*S,-1e8f);
 for(int ti=0;ti<F;ti++){
  const float *a=v+8*f[3*ti],*b=v+8*f[3*ti+1],*c=v+8*f[3*ti+2];
  float det=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(det>-.000001f)continue;
  int x0=std::max(0,(int)floor(std::min({a[0],b[0],c[0]}))),x1=std::min(S-1,(int)ceil(std::max({a[0],b[0],c[0]})));
  int y0=std::max(0,(int)floor(std::min({a[1],b[1],c[1]}))),y1=std::min(S-1,(int)ceil(std::max({a[1],b[1],c[1]})));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   float X=x+.5f-a[0],Y=y+.5f-a[1];float s=(X*(c[1]-a[1])-Y*(c[0]-a[0]))/det,t=((b[0]-a[0])*Y-(b[1]-a[1])*X)/det,r=1.f-s-t;if(std::min({s,t,r})<0)continue;int k=y*S+x;float d=r*a[2]+s*b[2]+t*c[2];if(d<=z[k])continue;z[k]=d;mask[k]=255;
   float L[8];for(int i=3;i<8;i++)L[i]=r*a[i]+s*b[i]+t*c[i];
   float norm=sqrt(L[5]*L[5]+L[6]*L[6]+L[7]*L[7])+1e-8;
   float diffuse=std::max(0.f,(-.36f*L[5]+.51f*L[6]+.78f*L[7])/norm);
   float spec=std::pow(std::max(0.f,(-.21f*L[5]+.29f*L[6]+.933f*L[7])/norm),28.f)*10;
   float u=std::clamp(L[3]*(w-1),0.f,(float)(w-1)),v0=std::clamp(L[4]*(h-1),0.f,(float)(h-1));int ix=u,iy=v0,ix1=std::min(w-1,ix+1),iy1=std::min(h-1,iy+1);float fx=u-ix,fy=v0-iy;
   for(int j=0;j<3;j++){float col=tex[(iy*w+ix)*3+j]*(1-fx)*(1-fy)+tex[(iy*w+ix1)*3+j]*fx*(1-fy)+tex[(iy1*w+ix)*3+j]*(1-fx)*fy+tex[(iy1*w+ix1)*3+j]*fx*fy;image[3*k+j]=std::clamp(col*(.73f+.32f*diffuse)+spec,0.f,255.f);}
  }
 }
}

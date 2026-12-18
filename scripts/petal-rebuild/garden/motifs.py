"""Evaluate the bright internal motifs, from GLB UV + albedo, against the official SVG (not an image-to-image lighting comparison)."""
import os
os.environ['GARDEN_RASTER']='raster-albedo.so'
from compare import *
palette={'clover':('#2e933c','#39b54a'),'leaf':('#2e933c','#39b54a'),'goldenleaf':('#bebe2a','#ebeb34'),'rose':('#cf78a3','#ff94c9')}
def motif(im,ma,k):
 rgb=np.asarray(im,dtype=float)
 def rgbhex(h):
  return np.array([int(h[i:i+2],16) for i in [1,3,5]])
 lo,hi=map(rgbhex,palette[k]);return (np.sum((rgb-hi)**2,axis=-1) < np.sum((rgb-lo)**2,axis=-1)) & (np.asarray(ma)>127)
for k in SPEC:
 a=motif(*rawref(k,512),k);b=motif(*render(OUT/(k+'.glb'),k),k)
 print('%s motif region IoU = %.4f'%(k,np.sum(a&b)/np.sum(a|b)))

"""Rasterize an SVG byte string via librsvg and Cairo on Debian (no display)."""
import ctypes as c
from ctypes.util import find_library
import io,sys, numpy as np
from PIL import Image
lib=c.CDLL(find_library('rsvg-2')); cr=c.CDLL(find_library('cairo'));g=c.CDLL(find_library('gobject-2.0'))
def setf(lib,name,out,*args):
 fn=getattr(lib,name);fn.restype=out;fn.argtypes=args;return fn
P=c.c_void_p;I=c.c_int;D=c.c_double
new=setf(lib,'rsvg_handle_new_from_data',P,P,c.c_size_t,P)
class Rect(c.Structure):_fields_=[(x,D) for x in ('x','y','width','height')]
draw=setf(lib,'rsvg_handle_render_document',I,P,P,c.POINTER(Rect),P)
surf=setf(cr,'cairo_image_surface_create',P,I,I,I);create=setf(cr,'cairo_create',P,P);flush=setf(cr,'cairo_surface_flush',None,P);data=setf(cr,'cairo_image_surface_get_data',P,P);end=setf(cr,'cairo_destroy',None,P);endS=setf(cr,'cairo_surface_destroy',None,P);unref=setf(g,'g_object_unref',None,P)
def raster(svg,size):
 r=new(svg,len(svg),None);assert r
 s=surf(0,size,size);ct=create(s);assert draw(r,ct,c.byref(Rect(0,0,size,size)),None);flush(s)
 pix=np.frombuffer(c.string_at(data(s),size*size*4),dtype=np.uint8).reshape((size,size,4))[...,[2,1,0,3]].copy();a=pix[...,3:]/255;pix[...,:3]=np.uint8(np.clip(pix[...,:3]/np.maximum(a,1e-8),0,255))
 end(ct);endS(s);unref(r);return Image.fromarray(pix)

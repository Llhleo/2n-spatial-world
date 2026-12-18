import ctypes as c,xml.etree.ElementTree as e,io
from PIL import Image,ImageDraw
from pathlib import Path
r=c.CDLL('librsvg-2.so.2');g=c.CDLL('libgobject-2.0.so.0');cai=c.CDLL('libcairo.so.2')
p=c.c_void_p; f=c.c_double; u=c.c_uint;i=c.c_int
def func(o,n,at,rt):q=getattr(o,n);q.argtypes=at;q.restype=rt;return q
load=func(r,'rsvg_handle_new_from_data',[p,c.c_size_t,p],p); surf=func(cai,'cairo_image_surface_create',[i,i,i],p);ctx=func(cai,'cairo_create',[p],p); put=func(r,'rsvg_handle_render_document',[p,p,p,p],i);file=func(cai,'cairo_surface_write_to_png',[p,c.c_char_p],i);drop=func(g,'g_object_unref',[p],None);dk=func(cai,'cairo_destroy',[p],None);ds=func(cai,'cairo_surface_destroy',[p],None)
def raster(s,path,N=512):
 s=e.tostring(s);h=load(s,len(s),None);a=surf(0,N,N);b=ctx(a);viewport=(f*4)(0,0,N,N);assert put(h,b,viewport,None);file(a,str(path).encode());dk(b);ds(a);drop(h);return Image.open(path).convert('RGBA')

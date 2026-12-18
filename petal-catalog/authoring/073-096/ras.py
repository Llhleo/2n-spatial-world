import ctypes as c,io
from PIL import Image
R=c.CDLL('librsvg-2.so.2');C=c.CDLL('libcairo.so.2');G=c.CDLL('libgobject-2.0.so.0');P=c.c_void_p;D=c.c_double;I=c.c_int
def api(lib,n,out,*arg):
 f=getattr(lib,n);f.argtypes=arg;f.restype=out;return f
create=api(R,'rsvg_handle_new_from_data',P,c.c_char_p,c.c_size_t,P);surf=api(C,'cairo_image_surface_create',P,I,I,I);ctx=api(C,'cairo_create',P,P);render=api(R,'rsvg_handle_render_document',I,P,P,P,P);write=api(C,'cairo_surface_write_to_png_stream',I,P,P,P);delctx=api(C,'cairo_destroy',None,P);delsurf=api(C,'cairo_surface_destroy',None,P);unref=api(G,'g_object_unref',None,P)
def raster(buf,s=768):
 handle=create(buf,len(buf),None);surface=surf(0,s,s);cr=ctx(surface);rect=(D*4)(0,0,s,s);assert render(handle,cr,c.byref(rect),None)
 f=io.BytesIO()
 @c.CFUNCTYPE(I,P,P,c.c_uint)
 def send(_,p,n): f.write(c.string_at(p,n));return 0
 assert write(surface,send,None)==0; unref(handle);delctx(cr);delsurf(surface);f.seek(0);return Image.open(f).convert('RGBA')
if __name__=='__main__':
 from xml.etree import ElementTree as E
 from PIL import ImageDraw
 from pathlib import Path
 sheet=Image.new('RGB',(6*168,4*182),'#acb9c5');d=ImageDraw.Draw(sheet)
 for n in range(73,97):
  r=E.parse(f'sources/{n}.svg').getroot()
  for el in list(r)[-2:]:r.remove(el)
  im=raster(E.tostring(r));im.save(f'sources/{n}-ref.png');im=im.crop(im.getbbox());im.thumbnail((148,149));a,b=(n-73)%6*168,(n-73)//6*182;sheet.paste(im,(a+(168-im.width)//2,b+(153-im.height)//2),im);d.text((a+74,b+156),str(n),fill='#131820')
 sheet.save('sources/icons.png')

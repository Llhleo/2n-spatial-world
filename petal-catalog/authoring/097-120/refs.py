from pathlib import Path
from xml.etree import ElementTree as E
import cairo,ctypes as C,io,sys
from ctypes.util import find_library
lib=C.CDLL(find_library('rsvg-2'));go=C.CDLL(find_library('gobject-2.0'));P=C.c_void_p
lib.rsvg_handle_new_from_data.argtypes=[C.c_char_p,C.c_size_t,P];lib.rsvg_handle_new_from_data.restype=P
lib.rsvg_handle_render_cairo.argtypes=[P,P];go.g_object_unref.argtypes=[P]
from PIL import Image
def raster(i,els=None,size=768):
 p=E.parse('sources/%s.svg'%i);r=p.getroot();arts=list(r)[:-2]; assert list(r)[-1].get('fill')=='#fff'
 keep=arts if els is None else [list(r)[j] for j in els]
 for e in list(r):
  if e not in keep:r.remove(e)
 raw=E.tostring(r);h=lib.rsvg_handle_new_from_data(raw,len(raw),None);s=cairo.ImageSurface(cairo.FORMAT_ARGB32,size,size);ctx=cairo.Context(s);v=list(map(float,r.get('viewBox').split()));ctx.scale(size/v[2],size/v[3]);ptr=P.from_address(id(ctx)+16);assert lib.rsvg_handle_render_cairo(h,ptr);go.g_object_unref(h)
 b=io.BytesIO();s.write_to_png(b);b.seek(0);return Image.open(b).convert('RGBA')
if __name__=='__main__':
 from PIL import ImageDraw,ImageFont
 im=Image.new('RGB',(1020,760),'#384451');d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
 for j in range(24):
  i=97+j; g=raster(i);g.save('sources/%s-full.png'%i);g=g.crop(g.getbbox());g.thumbnail((156,137));x=j%6*170;y=j//6*190;im.paste(g,(x+(170-g.width)//2,y),g)
  p=raster(i,[-1]);p=p.crop(p.getbbox());p.thumbnail((145,33));im.paste(p,(x+20,y+142),p);d.text((x+3,y+142),str(i),font=f,fill='#fff')
 im.save('/tmp/mont97.jpg')

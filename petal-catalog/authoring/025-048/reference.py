"""Download SVG on demand; SVG bytes stay in cache, never copied to delivery."""
import ctypes as C, xml.etree.ElementTree as E, hashlib, urllib.request, sys, json
from pathlib import Path
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];CACHE=ROOT/'cache'; CACHE.mkdir(exist_ok=True)
P=C.c_void_p
R=C.CDLL('librsvg-2.so.2');G=C.CDLL('libcairo.so.2');O=C.CDLL('libgobject-2.0.so.0')
def fn(lib,n,ret,args):
 f=getattr(lib,n);f.restype=ret;f.argtypes=args;return f
load=fn(R,'rsvg_handle_new_from_data',P,[P,C.c_size_t,P]);render=fn(R,'rsvg_handle_render_cairo',C.c_int,[P,P]);surface=fn(G,'cairo_image_surface_create',P,[C.c_int,C.c_int,C.c_int]);ctx=fn(G,'cairo_create',P,[P]);scale=fn(G,'cairo_scale',None,[P,C.c_double,C.c_double]);save=fn(G,'cairo_surface_write_to_png',C.c_int,[P,C.c_char_p]);dc=fn(G,'cairo_destroy',None,[P]);ds=fn(G,'cairo_surface_destroy',None,[P]);unref=fn(O,'g_object_unref',None,[P])
def raster(i):
 p=CACHE/f'{i}.svg';url=f'https://florr.io/petals/{i}.svg'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url).read())
 data=p.read_bytes(); expected=json.loads((Path(__file__).with_name("pins.json")).read_text())[str(i)];assert hashlib.sha256(data).hexdigest()==expected, "Official reference changed; review before rebuilding";root=E.fromstring(data);assert root[-1].get('fill')=='#fff' and root[-2].get('stroke')=='#000'
 for e in list(root)[-2:]:root.remove(e)
 b=E.tostring(root);h=load(b,len(b),None);s=surface(0,1320,1320);c=ctx(s);scale(c,12.,12.);assert render(h,c);save(s,str(CACHE/f'h{i}.png').encode());dc(c);ds(s);unref(h)
 return hashlib.sha256(data).hexdigest()
if __name__=='__main__':
 for i in range(25,49):raster(i)

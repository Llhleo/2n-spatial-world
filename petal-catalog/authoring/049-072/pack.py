import io,struct,json,numpy as np
def pack(p,f,n,uv,atlas,name,texture):
 b=bytearray();views=[]
 def add(data,t=None):
  b.extend(b'\0'*(-len(b)%4));v={'buffer':0,'byteOffset':len(b),'byteLength':len(data)};views.append(v);b.extend(data)
  if t:v['target']=t
  return len(views)-1
 idx=add(np.asarray(f,'<u2').tobytes(),34963);pos=add(np.asarray(p,'<f4').tobytes(),34962);nor=add(np.asarray(n,'<f4').tobytes(),34962);tex=add(np.asarray(uv,'<f4').tobytes(),34962)
 im=io.BytesIO();atlas.save(im,format='PNG',optimize=True);v=add(im.getvalue())
 acc=[{'bufferView':idx,'componentType':5123,'count':int(f.size),'type':'SCALAR'},{'bufferView':pos,'componentType':5126,'count':len(p),'type':'VEC3','min':p.astype('f4').min(0).tolist(),'max':p.astype('f4').max(0).tolist()},{'bufferView':nor,'componentType':5126,'count':len(n),'type':'VEC3'},{'bufferView':tex,'componentType':5126,'count':len(uv),'type':'VEC2'}]
 j={'asset':{'version':'2.0','generator':'Catalog atelier – solid modeling and icon pigment'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],'meshes':[{'name':name,'primitives':[{'attributes':{'POSITION':1,'NORMAL':2,'TEXCOORD_0':3},'indices':0,'material':0}]}],'materials':[{'name':name+' pigment','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'roughnessFactor':.55,'metallicFactor':0}}],'textures':[{'source':0}],'images':[{'bufferView':v,'mimeType':'image/png'}],'accessors':acc,'buffers':[{'byteLength':len(b)}],'bufferViews':views}
 js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);b.extend(b'\0'*(-len(b)%4));return struct.pack('<4sII',b'glTF',2,28+len(js)+len(b))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(b),b'BIN\0')+b

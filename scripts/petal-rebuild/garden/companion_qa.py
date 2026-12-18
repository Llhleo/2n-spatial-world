from compare import *
from PIL import ImageOps
spec={'front':(0,0),'three-quarter':(45,15),'side':(90,0),'top':(0,90),'back':(180,0),'back-three-quarter':(135,15)}
report={};data=json.loads((ROOT/'companion_measurements.json').read_text())
for k in data:
 lo=OUT/(k+'.glb');hi=ROOT/'companion'/(k+'.glb');p,n,u,idx,img=arrays(hi);assert img.shape[:2]==(1024,1024);assert len(idx)>=2*len(arrays(lo)[3])
 m={}
 for view,(y,b) in spec.items():
  lm=render(lo,k,y,b)[1];hm=render(hi,k,y,b)[1];a=np.asarray(lm)>127;c=np.asarray(hm)>127
  m[view]=round(float(np.sum(a&c)/np.sum(a|c)),4)
 assert min(m.values())>.97
 report[k]={'kind':'garden','name':k,'source_sha256':data[k]['sourceSHA256'],'source':data[k]['source'],'ground_triangles':len(arrays(lo)[3]),'display_triangles':len(idx),'display_bytes':hi.stat().st_size,'texture_size':[1024,1024],'silhouette_iou':m}
print(json.dumps(report,indent=2));(ROOT/'companion_qa.json').write_text(json.dumps(report,indent=2))

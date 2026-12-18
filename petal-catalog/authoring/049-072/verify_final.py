"""Run this from project root after all models exist. Re-render changed bytes."""
from pathlib import Path
import subprocess,json,os,time
env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
while True:
 if len(list(Path('models').glob('*.glb')))==24:break
 time.sleep(3)
subprocess.run(['python','sources/clean.py'],env=env,check=True)
subprocess.run(['python','sources/topology.py'],env=env,check=True)
todo=[]
for f in sorted(Path('models').glob('*.glb')):
 t=json.loads(Path('qa/'+f.stem+'-topology.json').read_text());p=Path('qa/'+f.stem+'.json')
 j=json.loads(p.read_text()) if p.exists() else {}
 if j.get('sha256')!=t['sha256']:todo.append(str(int(f.stem[:3])))
if todo:subprocess.run(['python','sources/capture.py',*todo],env=env,check=True)
subprocess.run(['python','sources/report.py'],check=True)
subprocess.run(['python','sources/summary.py'],check=True)

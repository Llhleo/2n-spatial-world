"""Run beside build.py: python3 rebuild_compass.py BASELINE_REPO OUTPUT_REPO.
Reads the baseline placement extents and writes only the two Compass GLBs.
Use the same Python dependencies as build.py. No downloads required.
"""
from pathlib import Path
import sys, json, struct
import numpy as np
from compass_profile import compass

def main(repo, out):
    # Use the canonical single-draw packer. No change to the other models.
    sys.path.append(str(repo/'studies/icon-rebuild-jungle-hell'))
    from build import pack
    for display in [False, True]:
        path=Path('public/assets')/('companion-display' if display else 'jungle-petals')/'compass.glb'
        old=(repo/path).read_bytes();j=json.loads(old[20:20+struct.unpack_from('<I',old,12)[0]])
        a=j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['POSITION']]
        lo,hi=np.array(a['min']),np.array(a['max'])
        p,f,n,uv,tex=compass(hi-lo,(hi+lo)/2,display)
        target=out/path; target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(pack(p,f,n,uv,tex,'compass',tex.width))
        print(path, len(f),len(p),target.stat().st_size)
if __name__=='__main__':main(*map(Path,sys.argv[1:3]))

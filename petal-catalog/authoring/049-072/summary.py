from pathlib import Path
import json
rows=json.loads(Path('manifest.json').read_text());tt=Path('REPORT.md')
ss=['# 049–072 / verification ledger','',str(len(rows))+' species represented; '+str(sum(r['status']=='verified' for r in rows))+' pass all three gates. The retained original Tomato is an explicit exception, not a pass.','', '| ID | Species | Front IoU | RGB MAE / 255 | Depth/front span | Triangles | Open / nonmanifold edges | WebGL2 views | Status |','|---:|---|---:|---:|---:|---:|---:|---:|---|']
for r in rows:
 fg=r['gate1'];t=r['gate2'];v=r['gate3'];ss.append(f"|{r['id']}|[{r['fullName']}]({r['source']})|{fg['frontIoU']:.4f}|{fg['rgbMAE255']:.2f}|{t['depthToFrontSpan']:.3f}|{t['triangles']:,}|{t['openEdges']} / {t['nonmanifoldEdges']}|{len(v['cameraCoverage'])}|{r['status']}|")
ss+=['','All 4 views are rendered by a native Chromium software WebGL2 context with Three.js r180 GLTFLoader, not simulated projections. See README for the exact metric, coloring, alignment and eligibility rules. The retained Tomato is the deliberately unchanged original visual; it renders, but the art does not exactly match the official numeric icon and its mesh is open. Exact grounds and numeric measurements are in manifest.json.','', '## Individual modeling notes','']
ss += [f"- **{r['id']} {r['fullName']}** ({r['shortLabel']}): {r['shape']}" for r in rows]
tt.write_text('\n'.join(ss)+'\n')

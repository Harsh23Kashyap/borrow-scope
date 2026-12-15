"""Publish only the explicit browser runtime allowlist."""
import hashlib
import json
from pathlib import Path
import shutil
r=Path(__file__).resolve().parent
names=['index.html','app.js','presentation.js','review.mjs','study.json','data-hash.txt',
       'fonts/bricolage-grotesque-OFL.txt','fonts/bricolage-grotesque-SOURCE.txt','fonts/bricolage-grotesque-normal-200-800-75-100-latin.woff2',
       'fonts/public-sans-OFL.txt','fonts/public-sans-SOURCE.txt','fonts/public-sans-normal-100-900-latin.woff2']
assert {str(p.relative_to(r/'site')) for p in (r/'site').rglob('*') if p.is_file()}==set(names)
out=r/'public-site'
out.mkdir(exist_ok=False)
files=[]
for name in names:
    source=r/'site'/name
    assert not source.is_symlink()
    target=out/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    files.append({'path':name,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
manifest={'files':files,'scope':'Browser runtime only. Scientific code/results stay in the repository, not the served artifact.'}
(r/'WEBSITE_RELEASE.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Packaged',len(files),'allowlisted runtime files.')

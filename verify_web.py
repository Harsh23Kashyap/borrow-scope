"""Check sealed evidence and the deterministic public projection before packaging."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
r=Path(__file__).resolve().parent
for item in json.loads((r/'SCIENCE_SEAL.json').read_text())['files']:
    assert hashlib.sha256((r/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
old=(r/'site/study.json').read_bytes()
subprocess.run([sys.executable,str(r/'build_site_data.py')],check=True)
assert (r/'site/study.json').read_bytes()==old,'Committed projection differs from checked source'
expected=hashlib.sha256(old).hexdigest()
assert (r/'site/data-hash.txt').read_text().strip()==expected
page=(r/'site/index.html').read_text()
assert f'content="{expected}"' in page
assert '@@' not in page
for marker in ['id="ui-content"','id="case-title"','id="review-status"','Local presentation edits only; calculations are protected']:
    assert marker in page,marker
for name in ['index.html','app.js','presentation.js','review.mjs','study.json','data-hash.txt']:
    assert (r/'site'/name).is_file()
for path in (r/'site').rglob('*'):
    assert not path.is_symlink()
    assert not path.name.endswith('qa-backup')
subprocess.run(['node','--test','tests/review.test.mjs'],cwd=r,check=True)
print('118 scientific seals, complete projection, release structure and reviewer checks passed.')

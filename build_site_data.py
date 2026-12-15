"""Project complete, independently checked saved evidence into the web application."""
import hashlib
import json
from pathlib import Path
import sys
root = Path(__file__).resolve().parent
sys.path.insert(0,str(root/'scripts'))
from verify_results import verify
from study import PATCHES, WRAPPER_PATCH
results = root/'results/first-study'
validation = verify(results, root/'INPUT_FREEZE.json')
records = {r['id']: r for r in json.loads((results/'processes.json').read_text())}
manifest = json.loads((results/'input-manifest.json').read_text())
labels={'original':'Unchanged source','client_bounds':'Invalid client index','client_computation':'Changed computation','trusted_body':'Changed trusted accessor'}
cases=[]
for row in manifest['cases']:
    name=row['id'];process=records[name+'--verify']
    stderr=(results/f'{name}--verify.stderr.txt').read_text()
    if process['exit_code']==0 and not process['timed_out']:status='accepted'
    elif process['exit_code']==1 and 'error[FLUX]: precondition might not hold' in stderr:status='rejected'
    else:status='timeout' if process['timed_out'] else 'tool_error'
    bounded=json.loads((results/f'{name}--execute.stdout.txt').read_text())
    patch=PATCHES[row['family']].get(row['variant'])
    if row['variant']=='trusted_body':patch=WRAPPER_PATCH
    cases.append({**row,'label':labels[row['variant']],'verifier_status':status,'verifier_exit':process['exit_code'],'diagnostics':stderr,
                  'bounded':{k:bounded[k] for k in ['total','passed','wrong','panics','examples']},'patch':list(patch) if patch else None})
baselines=[]
for name,record in records.items():
    if not name.startswith('baseline--'):continue
    stderr=(results/f'{name}.stderr.txt').read_text()
    tool=name.split('--')[1]
    assert record['exit_code']==0 and not record['timed_out']
    if tool=='prusti':assert 'Successful verification of ' in stderr
    baselines.append({'id':name,'tool':tool,'program':name.split('--')[2],'status':'accepted','exit_code':0,'diagnostics':stderr})
assert len(cases)==12 and len(baselines)==15
body={'schema':1,'study_run':49625457561,'validation_scope':'All35016 saved outcomes checked by independent Python definitions, and all27 verifier receipts checked.','cases':cases,'baselines':baselines,
      'limits':'Twelve authored, dependent cases on three selected algorithms. Bounded tests are not general proofs. No universal verifier improvement, paper timing replication, WaVe execution or paired Prusti mutation comparison.','component':json.loads((root/'results/timing-component-first/receipt.json').read_text())}
site=root/'site';site.mkdir(exist_ok=True)
data=json.dumps(body,ensure_ascii=False,separators=(',',':')).encode()
(site/'study.json').write_bytes(data)
(site/'data-hash.txt').write_text(hashlib.sha256(data).hexdigest()+'\n')
print(f'Projected12cases,15baselines and all source-backed witnesses;{len(data)}bytes.')

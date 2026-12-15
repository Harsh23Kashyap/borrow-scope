"""Exercise reviewed historical timing functions on two authored processes."""
import ast
import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parent.parent
protocol = json.loads((root / 'COMPONENT_PROTOCOL.json').read_text())
source = root / 'sources/upstream-code/src/table1.py'
assert hashlib.sha256(source.read_bytes()).hexdigest() == protocol['source_sha256']
tree = ast.parse(source.read_text())
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in ('mean', 'timeit')]
assert {node.name for node in functions} == {'mean', 'timeit'}
module = ast.Module(body=functions, type_ignores=[])
namespace = {'subprocess': subprocess, 'time': time}
exec(compile(module, str(source), 'exec'), namespace)
output = root / 'results/timing-component-first'
output.mkdir(parents=True, exist_ok=False)
records = []
for fixture in protocol['fixtures']:
    command = [sys.executable, '-c', f"raise SystemExit({fixture['child_exit_code']})"]
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        elapsed = namespace['timeit'](fixture['name'], command, repeat=1)
    direct = subprocess.run(command, capture_output=True)
    assert direct.returncode == fixture['child_exit_code']
    records.append({'fixture': fixture['name'], 'command': command,
                    'original_returned_seconds': elapsed,
                    'original_stdout': captured.getvalue(),
                    'original_printed_success_tick': '✓' in captured.getvalue(),
                    'direct_exit_code': direct.returncode})
receipt = {'protocol_sha256': hashlib.sha256((root/'COMPONENT_PROTOCOL.json').read_bytes()).hexdigest(),
           'source_sha256': protocol['source_sha256'], 'fixtures': records,
           'all_source_functions_unmodified': True,
           'actual_verifier_or_published_benchmark_executed': False,
           'no_general_detector_or_timing_claim': True}
(output/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt, indent=2))

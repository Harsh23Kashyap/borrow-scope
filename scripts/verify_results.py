"""Check every saved bounded outcome with independent Python definitions."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

def vectors(limit):
    return [v for n in range(limit+1) for v in itertools.product((-1,0,1),repeat=n)]

def verify(root, freeze):
    manifest = json.loads((root / "input-manifest.json").read_text())
    expected = json.loads(freeze.read_text())
    assert manifest == expected, "Prepared inputs differ from prospective freeze"
    records = json.loads((root / "processes.json").read_text())
    terminal = json.loads((root / "terminal.json").read_text())
    assert terminal["terminal"] is True and len(records) == 51
    assert len({r["id"] for r in records}) == 51
    for r in records:
        for stream in ("stdout","stderr"):
            body = (root / f"{r['id']}.{stream}.txt").read_bytes()
            assert hashlib.sha256(body).hexdigest() == r[f"{stream}_sha256"]
    verifier = [r for r in records if r["id"].startswith("baseline--") or r["id"].endswith("--verify")]
    assert len(verifier) == 27
    index = {r["id"]:r for r in records}
    checks = []
    for case in expected["cases"]:
        name, family = case["id"], case["family"]
        for phase in ("compile","execute"):
            record = index[name+"--"+phase]
            assert record["exit_code"] == 0 and not record["timed_out"], (name,phase)
        data = json.loads((root / f"{name}--execute.stdout.txt").read_text())
        observed, passed, panics = set(), 0, 0
        for row in data["observations"]:
            if family == "bsearch":
                a,key,result = tuple(row["input"]),row["key"],row["returned"]
                identity = (a,key)
                assert a in vectors(5) and list(a) == sorted(a) and key in range(-2,3)
                good = not row["panic"] and isinstance(result,int) and ((0 <= result < len(a) and a[result] == key) if key in a else result == len(a))
            elif family == "dotprod":
                a,b = tuple(row["a"]),tuple(row["b"])
                identity = (a,b)
                assert len(a) == len(b) and a in vectors(4) and b in vectors(4)
                good = not row["panic"] and row["returned"] == sum(x*y for x,y in zip(a,b))
            else:
                a = tuple(row["input"])
                identity = a
                assert a in vectors(6)
                good = not row["panic"] and row["returned"] == sorted(a)
            assert type(row["panic"]) is bool
            assert identity not in observed
            observed.add(identity)
            passed += int(good)
            panics += int(row["panic"])
        assert len(observed) == data["total"] == case["bounded_inputs"]
        assert passed == data["passed"]
        assert panics == data["panics"]
        assert data["wrong"] == data["total"]-passed-panics
        checks.append({"id":name,"total":data["total"],"passed":passed,"wrong":data["wrong"],"panics":panics})
    report = {"all_35016_saved_outcomes_independently_checked":sum(r["total"] for r in checks)==35016,
              "verifier_attempts_checked":len(verifier),"cases":checks,
              "verifier_nonzero_or_timeout":[r["id"] for r in verifier if r["exit_code"]!=0 or r["timed_out"]],
              "not_a_general_proof":True}
    assert report["all_35016_saved_outcomes_independently_checked"]
    return report

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("results",type=Path)
    p.add_argument("freeze",type=Path)
    args=p.parse_args()
    report=verify(args.results,args.freeze)
    target=args.results / "independent-validation.json"
    target.write_text(json.dumps(report,indent=2)+"\n")
    print("Checked 27 verifier receipts and all 35,016 bounded outcomes.")

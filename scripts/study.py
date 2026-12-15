"""Run the frozen historical benchmarks and authored contract-boundary cases."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

PIN = "9cc75d27121f8adecddebe7fd2410e63f845424d"
BENCHMARKS = ["bsearch", "dotprod", "fft", "heapsort", "simplex", "kmeans", "kmp"]
FAMILIES = ["bsearch", "dotprod", "heapsort"]
VARIANTS = ["original", "client_bounds", "client_computation", "trusted_body"]
PATCHES = {
    "bsearch": {
        "client_bounds": ("items.get(middle)", "items.get(size)"),
        "client_computation": ("return middle;", "return size;"),
    },
    "dotprod": {
        "client_bounds": ("v1.get(i)", "v1.get(n)"),
        "client_computation": ("sum += x1 * x2;", "sum += x1 + x2;"),
    },
    "heapsort": {
        "client_bounds": ("vec.get(root)", "vec.get(vec.len())"),
        "client_computation": ("vec.swap(start, end);", "// Authored case: omit this swap."),
    },
}
WRAPPER_PATCH = ("&self.inner[i]", "&self.inner[i + 1]")

COMMON_TEST = r'''
fn study_vectors(max: usize) -> Vec<Vec<i32>> {
    let mut all = Vec::new();
    for n in 0..=max {
        for mut code in 0..3usize.pow(n as u32) {
            let mut row = Vec::new();
            for _ in 0..n { row.push((code % 3) as i32 - 1); code /= 3; }
            all.push(row);
        }
    }
    all
}
fn study_rvec(row: &[i32]) -> RVec<i32> {
    let mut out = RVec::new();
    for value in row { out.push(*value); }
    out
}
fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    let (mut total, mut passed, mut wrong, mut panics) = (0usize,0usize,0usize,0usize);
    let mut examples: Vec<String> = Vec::new();
    let mut observations: Vec<String> = Vec::new();
    STUDY_BODY
    println!("{{\"total\":{},\"passed\":{},\"wrong\":{},\"panics\":{},\"examples\":[{}],\"observations\":[{}]}}", total, passed, wrong, panics, examples.join(","), observations.join(","));
}
'''
TESTS = {
    "bsearch": r'''
    for row in study_vectors(5).into_iter().filter(|r| r.windows(2).all(|w| w[0] <= w[1])) {
        for key in -2..=2 {
            total += 1;
            let result = std::panic::catch_unwind(|| binary_search(key, &study_rvec(&row)));
            observations.push(format!("{{\"input\":{:?},\"key\":{},\"returned\":{},\"panic\":{}}}",row,key,result.as_ref().ok().map(|v|v.to_string()).unwrap_or("null".into()),result.is_err()));
            let good = match result {
                Ok(index) => if row.contains(&key) { index < row.len() && row[index] == key } else { index == row.len() },
                Err(_) => false,
            };
            if good { passed += 1; } else {
                if result.is_err() { panics += 1; } else { wrong += 1; }
                if examples.len() < 10 { examples.push(format!("{{\"input\":{:?},\"key\":{},\"returned\":{},\"panic\":{}}}",row,key,result.as_ref().ok().map(|v|v.to_string()).unwrap_or("null".into()),result.is_err())); }
            }
        }
    }
''',
    "dotprod": r'''
    let rows = study_vectors(4);
    for a in &rows { for b in rows.iter().filter(|b| b.len() == a.len()) {
        total += 1;
        let expected: i32 = a.iter().zip(b.iter()).map(|(x,y)| x*y).sum();
        let result = std::panic::catch_unwind(|| dotprod(&study_rvec(a),study_rvec(b)));
        observations.push(format!("{{\"a\":{:?},\"b\":{:?},\"returned\":{},\"panic\":{}}}",a,b,result.as_ref().ok().map(|v|v.to_string()).unwrap_or("null".into()),result.is_err()));
        if result.as_ref().map(|v| *v == expected).unwrap_or(false) { passed += 1; } else {
            if result.is_err() { panics += 1; } else { wrong += 1; }
            if examples.len() < 10 { examples.push(format!("{{\"a\":{:?},\"b\":{:?},\"expected\":{},\"returned\":{},\"panic\":{}}}",a,b,expected,result.as_ref().ok().map(|v|v.to_string()).unwrap_or("null".into()),result.is_err())); }
        }
    }}
''',
    "heapsort": r'''
    for row in study_vectors(6) {
        total += 1;
        let mut expected = row.clone(); expected.sort();
        let result = std::panic::catch_unwind(|| { let mut v = study_rvec(&row); heap_sort(&mut v); v.study_snapshot().to_vec() });
        observations.push(format!("{{\"input\":{:?},\"returned\":{},\"panic\":{}}}",row,result.as_ref().ok().map(|v|format!("{:?}",v)).unwrap_or("null".into()),result.is_err()));
        if result.as_ref().map(|v| *v == expected).unwrap_or(false) { passed += 1; } else {
            if result.is_err() { panics += 1; } else { wrong += 1; }
            if examples.len() < 10 { examples.push(format!("{{\"input\":{:?},\"expected\":{:?},\"returned\":{},\"panic\":{}}}",row,expected,result.as_ref().ok().map(|v|format!("{:?}",v)).unwrap_or("null".into()),result.is_err())); }
        }
    }
''',
}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Expected exactly one patch site: {before!r}")
    return text.replace(before, after, 1)

def prepare(source, work):
    head = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    if head != PIN:
        raise ValueError("Historical source revision mismatch")
    if subprocess.check_output(["git", "-C", str(source), "status", "--porcelain"], text=True):
        raise ValueError("Historical source checkout must be clean")
    work.mkdir(parents=True, exist_ok=False)
    manifest = {"source_head": head, "cases": []}
    for family in FAMILIES:
        original = source / "src/benchmarks/flux" / f"{family}.rs"
        wrapper = source / "src/benchmarks/flux/lib/rvec.rs"
        for variant in VARIANTS:
            case = work / f"{family}--{variant}"
            (case / "lib").mkdir(parents=True)
            text, lib = original.read_text(), wrapper.read_text()
            if variant in PATCHES[family]:
                text = replace_once(text, *PATCHES[family][variant])
            elif variant == "trusted_body":
                lib = replace_once(lib, *WRAPPER_PATCH)
            (case / "case.rs").write_text(text)
            (case / "lib/rvec.rs").write_text(lib)
            manifest["cases"].append({"id": case.name, "family": family, "variant": variant,
                "upstream_client_sha256": digest(original), "upstream_wrapper_sha256": digest(wrapper),
                "client_sha256": digest(case / "case.rs"), "wrapper_sha256": digest(case / "lib/rvec.rs"),
                "bounded_inputs": {"bsearch":280, "dotprod":7381, "heapsort":1093}[family]})
    (work / "input-manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    return manifest

def execute(argv, cwd, out, name, timeout):
    start = time.monotonic()
    try:
        run = subprocess.run(argv, cwd=cwd, capture_output=True, timeout=timeout)
        code, stdout, stderr, timed_out = run.returncode, run.stdout, run.stderr, False
    except subprocess.TimeoutExpired as exc:
        code, stdout, stderr, timed_out = None, exc.stdout or b"", exc.stderr or b"", True
    (out / f"{name}.stdout.txt").write_bytes(stdout)
    (out / f"{name}.stderr.txt").write_bytes(stderr)
    return {"id":name, "argv":argv, "exit_code":code, "timed_out":timed_out,
            "seconds":round(time.monotonic()-start,6),
            "stdout_sha256":hashlib.sha256(stdout).hexdigest(),
            "stderr_sha256":hashlib.sha256(stderr).hexdigest()}

def run_study(source, work, output, prepared=False):
    manifest = json.loads((work / "input-manifest.json").read_text()) if prepared else prepare(source, work)
    for row in manifest["cases"]:
        case = work / row["id"]
        if digest(case / "case.rs") != row["client_sha256"] or digest(case / "lib/rvec.rs") != row["wrapper_sha256"]:
            raise ValueError("Prepared verifier input hash mismatch")
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(work / "input-manifest.json", output / "input-manifest.json")
    records = []
    def save(record):
        records.append(record)
        (output / "processes.json").write_text(json.dumps(records,indent=2)+"\n")
    for tool in ["flux", "prusti"]:
        names = BENCHMARKS + (["lib/rmat"] if tool == "flux" else [])
        for name in names:
            base = source / "src/benchmarks" / tool
            argv = (["rustc-flux", "--crate-type=lib"] if tool == "flux" else
                    ["prusti-rustc", "-Pcheck_overflows=false", "-Coverflow-checks=off", "--crate-type=lib"])
            argv += [str(base / f"{name}.rs"), "--out-dir", str(work)]
            save(execute(argv, base, output, f"baseline--{tool}--{name.replace('/', '_')}",300))
    for row in manifest["cases"]:
        case = work / row["id"]
        save(execute(["rustc-flux", "--crate-type=lib", "case.rs"], case, output, row["id"]+"--verify",300))
        # Runtime-only observation helper reads the actual backing vector. It is
        # appended after verification and is never included in the verifier input.
        lib = case / "lib/rvec.rs"
        lib.write_text(lib.read_text()+"\nimpl<T> RVec<T> { pub fn study_snapshot(&self) -> &[T] { &self.inner } }\n")
        text = (case / "case.rs").read_text()
        (case / "runtime.rs").write_text(text+COMMON_TEST.replace("STUDY_BODY",TESTS[row["family"]]))
        compiled = execute(["rustc", "+nightly-2023-03-11", "--edition=2021", "-C", "overflow-checks=on", "runtime.rs", "-o", "runtime"],case,output,row["id"]+"--compile",120)
        save(compiled)
        if compiled["exit_code"] == 0:
            save(execute([str(case / "runtime")],case,output,row["id"]+"--execute",120))
    (output / "terminal.json").write_text(json.dumps({"terminal":True,"source_head":PIN,"expected_verifier_attempts":27,"recorded_processes":len(records),"waVe_executed":False,"not_a_paper_timing_replication":True},indent=2)+"\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("work",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--prepare-only",action="store_true")
    parser.add_argument("--prepared",action="store_true")
    args = parser.parse_args()
    if args.prepare_only:
        prepare(args.source.resolve(),args.work.resolve())
    else:
        run_study(args.source.resolve(),args.work.resolve(),args.output.resolve(),args.prepared)

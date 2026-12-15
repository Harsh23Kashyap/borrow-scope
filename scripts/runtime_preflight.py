"""Record historical tool availability only; never score a benchmark."""
import json
import os
from pathlib import Path
import subprocess
import time

IMAGE = "fluxrs/pldi23-artifact@sha256:8c95b75a437daa72ad1dc3c4d1a5c6b1a80ec7eae73e306f473b0a84a5c9cb9d"
COMMANDS = {
    "paths": "command -v rustc-flux; command -v prusti-rustc; command -v fixpoint; command -v z3",
    "toolchains": "rustup toolchain list",
    "rust": "rustc --version --verbose",
    "flux_driver_version": "rustc-flux --version",
    "prusti_version": "prusti-rustc --version",
    "z3": "z3 --version",
    "python": "python3 --version",
    "binary_hashes": "for tool in rustc-flux prusti-rustc fixpoint z3; do path=$(command -v $tool) || exit 1; sha256sum \"$path\" || exit 1; done",
}

def main():
    out = Path("results/runtime-preflight")
    out.mkdir(parents=True, exist_ok=False)
    receipt = {"image": IMAGE, "benchmark_executed": False, "commands": [],
               "run_id": os.getenv("GITHUB_RUN_ID"), "head": os.getenv("GITHUB_SHA")}
    for name, command in COMMANDS.items():
        argv = ["docker", "run", "--rm", "--network", "none", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges", "--cpus", "2", "--memory", "6g",
                IMAGE, "bash", "-e", "-c", command]
        start = time.monotonic()
        try:
            run = subprocess.run(argv, capture_output=True, text=True, timeout=180)
            code, stdout, stderr = run.returncode, run.stdout, run.stderr
        except subprocess.TimeoutExpired as exc:
            code, stdout, stderr = None, str(exc.stdout or ""), str(exc.stderr or "")
        (out / f"{name}.stdout.txt").write_text(stdout)
        (out / f"{name}.stderr.txt").write_text(stderr)
        receipt["commands"].append({"name": name, "command": command, "exit_code": code,
                                    "seconds": round(time.monotonic()-start, 6)})
        (out / "receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
        print(name, code, flush=True)
    receipt["all_availability_commands_succeeded"] = all(row["exit_code"] == 0 for row in receipt["commands"])
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    if not receipt["all_availability_commands_succeeded"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()

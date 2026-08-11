#!/usr/bin/env python3
"""Run a Python solution against every sample and custom test case.

Usage:
    python3 bin/test.py 1985A       # test problems/1985A/sol.py
    python3 bin/test.py             # test ./sol.py (run from inside a problem dir)

Reads test cases from  <problem>/samples/*.in  and  <problem>/custom/*.in,
pairing each N.in with N.out when the .out exists. A case with no .out just
shows your program's output (handy for stress/scratch cases).

Comparison ignores trailing whitespace on each line and trailing blank lines,
matching how Codeforces' token checker usually behaves.
"""
import glob
import os
import subprocess
import sys
import time

GREEN, RED, YELLOW, DIM, RESET = "\033[32m", "\033[31m", "\033[33m", "\033[2m", "\033[0m"


def norm(text):
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def find_problem_dir(arg):
    if arg:
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cand = os.path.join(repo, "problems", arg)
        if os.path.isdir(cand):
            return cand
        # Match by code prefix: 'test 4A' finds problems/4A-Watermelon.
        pdir = os.path.join(repo, "problems")
        hits = sorted(d for d in glob.glob(os.path.join(pdir, arg + "*"))
                      if os.path.isdir(d))
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            names = ", ".join(os.path.basename(h) for h in hits)
            sys.exit(f"Ambiguous '{arg}' — matches: {names}")
        if os.path.isdir(arg):
            return os.path.abspath(arg)
        sys.exit(f"No such problem directory: {arg}")
    return os.getcwd()


def gather_cases(pdir):
    cases = []
    for sub in ("samples", "custom"):
        d = os.path.join(pdir, sub)
        for inf in sorted(glob.glob(os.path.join(d, "*.in"))):
            outf = inf[:-3] + ".out"
            label = f"{sub}/{os.path.basename(inf)[:-3]}"
            cases.append((label, inf, outf if os.path.exists(outf) else None))
    return cases


def show_log(stderr):
    """Print anything the program wrote to stderr as a dimmed debug log."""
    text = stderr.rstrip()
    if text:
        print(f"    {DIM}┌ stderr (debug){RESET}")
        for line in text.split("\n"):
            print(f"    {DIM}│ {line}{RESET}")


def show_diff(expected, actual):
    exp, act = norm(expected), norm(actual)
    for i in range(max(len(exp), len(act))):
        e = exp[i] if i < len(exp) else DIM + "(missing)" + RESET
        a = act[i] if i < len(act) else DIM + "(missing)" + RESET
        mark = "  " if (i < len(exp) and i < len(act) and exp[i] == act[i]) else RED + "->" + RESET
        print(f"    {mark} line {i+1}: expected {e!r}  got {a!r}")


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    pdir = find_problem_dir(arg)
    sol = os.path.join(pdir, "sol.py")
    if not os.path.exists(sol):
        sys.exit(f"No sol.py in {pdir}")

    cases = gather_cases(pdir)
    if not cases:
        sys.exit(f"No test cases in {pdir}/samples or /custom")

    passed = 0
    checked = 0
    for label, inf, outf in cases:
        with open(inf) as f:
            stdin = f.read()
        start = time.time()
        try:
            proc = subprocess.run([sys.executable, sol], input=stdin,
                                  capture_output=True, text=True, timeout=10)
        except subprocess.TimeoutExpired:
            print(f"{RED}TIMEOUT{RESET} {label} (>10s)")
            continue
        ms = (time.time() - start) * 1000

        if proc.returncode != 0:
            print(f"{RED}RUNTIME ERROR{RESET} {label} ({ms:.0f}ms)")
            print(DIM + proc.stderr.strip() + RESET)
            continue

        if outf is None:
            print(f"{YELLOW}NO-EXPECTED{RESET} {label} ({ms:.0f}ms) — output:")
            print(DIM + proc.stdout.rstrip() + RESET)
            show_log(proc.stderr)
            continue

        checked += 1
        with open(outf) as f:
            expected = f.read()
        if norm(proc.stdout) == norm(expected):
            passed += 1
            print(f"{GREEN}PASS{RESET} {label} ({ms:.0f}ms)")
        else:
            print(f"{RED}FAIL{RESET} {label} ({ms:.0f}ms)")
            show_diff(expected, proc.stdout)
        show_log(proc.stderr)

    print(f"\n{passed}/{checked} checked case(s) passed"
          + (" — all green!" if checked and passed == checked else ""))
    sys.exit(0 if checked == passed else 1)


if __name__ == "__main__":
    main()

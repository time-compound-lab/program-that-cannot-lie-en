# Run each program; keep its output as a final comment
# Usage: python annotate.py ch01/beta.py ...
# PYTHONPATH includes lib/ so programs can import it
import os
import subprocess
import sys
from pathlib import Path

MARK = "# ---- Output ----"
LIB = str(Path(__file__).resolve().parent / "lib")


def annotate(path):
    p = Path(path)
    src = p.read_text(encoding="utf-8")
    body = src.split("\n" + MARK)[0].rstrip("\n")
    p.write_text(body + "\n", encoding="utf-8", newline="\n")
    res = subprocess.run(
        [sys.executable, p.name], cwd=p.parent,
        capture_output=True, text=True,
        encoding="utf-8", timeout=600,
        env={**os.environ, "PYTHONIOENCODING": "utf-8",
             "PYTHONPATH": LIB})
    out = res.stdout + res.stderr
    lines = [f"# {l}".rstrip() for l in
             out.rstrip("\n").splitlines()]
    p.write_text(body + "\n\n" + MARK + "\n"
                 + "\n".join(lines) + "\n",
                 encoding="utf-8", newline="\n")
    print(f"== {path} (exit {res.returncode})")
    print(out)


for a in sys.argv[1:]:
    annotate(a)

"""Run one step of a pipe and record the run in docs/pipes_txt/<pipe>.runs.csv, but only if the command succeeded.

The run file is evidence, not a plan (see README, "Recorded runs"): this script keeps it that way. It starts the command, takes the time (UTC) before
and after, and appends one row (step, started, ended, software) when the exit code is 0. A failed command writes nothing and gives its exit code back.

Usage (Windows cmd; everything after the double dash is the command, run without a shell):

  python py/record_run.py PIPE STEP [--software IRI] [--cwd DIR] [--dry-run] -- COMMAND [ARGUMENTS ...]

  PIPE      id of the pipe, e.g. alligator   (docs/pipes_txt/<PIPE>.txt must exist)
  STEP      id of a step of the pipe, e.g. alligatorca, alligator, amt   (a data store is refused)
  --software  IRI of the software in the version that ran (a version DOI is best; a commit URL will do)
  --cwd     directory the command is run in (default: the current one)
  --dry-run  check the arguments and show the row, run nothing

Example, the Alligator pipe with the tools of the Alpaka framework (the IRIs are the version DOIs of the Zenodo records):

  python py/record_run.py alligator alligatorca --software https://doi.org/10.5281/zenodo.24950476 --cwd C:\\data\\mydata -- alligator-ca counts.csv dates.csv -o mydata.agt

Needs nothing but the standard library and lp_pipes (rdflib)."""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import lp_pipes as L

FIELDS = ["step", "started", "ended", "software"]
IRI = re.compile(r"^https?://\S+$")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def check_step(pipe_id: str, step: str, root: Path = L.ROOT) -> None:
    """Refuse a pipe without a text file, a step that is not in the pipe and a data store."""
    f = root / "docs" / "pipes_txt" / f"{pipe_id}.txt"
    if not f.exists():
        raise SystemExit(f"error: no pipe '{pipe_id}' ({f} does not exist)")
    p = L.parse(pipe_id, f.read_text(encoding="utf8"))
    if step not in p.nodes:
        raise SystemExit(f"error: '{step}' is not a node of the pipe '{pipe_id}'; steps: {', '.join(n for n, v in p.nodes.items() if v.kind != 'store')}")
    if p.nodes[step].kind == "store":
        raise SystemExit(f"error: '{step}' is a data store of the pipe '{pipe_id}', not a step")


def append_row(pipe_id: str, row: dict, root: Path = L.ROOT) -> Path:
    """Append the row to docs/pipes_txt/<pipe>.runs.csv (the header is written for a new file)."""
    f = root / "docs" / "pipes_txt" / f"{pipe_id}{L.RUNS_SUFFIX}"
    new = not f.exists() or f.stat().st_size == 0
    with f.open("a", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in FIELDS})
    return f


def main(argv: list[str] | None = None, root: Path = L.ROOT) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--" not in argv:
        raise SystemExit("error: the command to run follows a double dash:  record_run.py PIPE STEP [options] -- COMMAND ...")
    cut = argv.index("--")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pipe")
    ap.add_argument("step")
    ap.add_argument("--software", default="", help="IRI of the software in the version that ran")
    ap.add_argument("--cwd", default=None, help="directory to run the command in")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv[:cut])
    cmd = argv[cut + 1:]
    if not cmd:
        raise SystemExit("error: no command after the double dash")
    if a.software and not IRI.match(a.software):
        raise SystemExit(f"error: --software must be an IRI (http:// or https://), got '{a.software}'")
    if a.cwd and not Path(a.cwd).is_dir():
        raise SystemExit(f"error: --cwd '{a.cwd}' is not a directory")
    check_step(a.pipe, a.step, root)
    if not a.software:
        print("warning: no --software; the run will not say which version ran", file=sys.stderr)
    if a.dry_run:
        print(f"dry run: would run {cmd} in {a.cwd or Path.cwd()} and record a run of '{a.step}' of '{a.pipe}'")
        return 0
    started = now()
    try:
        code = subprocess.run(cmd, cwd=a.cwd).returncode
    except FileNotFoundError as e:
        print(f"error: cannot start the command: {e}", file=sys.stderr)
        return 127
    ended = now()
    if code != 0:
        print(f"the command failed (exit code {code}); nothing recorded", file=sys.stderr)
        return code
    f = append_row(a.pipe, {"step": a.step, "started": started, "ended": ended, "software": a.software}, root)
    print(f"recorded: {a.step}, {started} to {ended}, {a.software or '(no software)'}  ->  {f}")
    print("next: python py/build_pipes.py && python py/lp_validate.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

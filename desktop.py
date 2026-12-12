"""Local helper for the Codex desktop project. Never launches a model process."""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from p_accept.cli import build_parser, cmd_evaluate
from p_accept.evaluators.desktop_adapter import DesktopEvaluator, Pending, read_json, write_json


def run(root):
    config = read_json(root / "run.json")
    argv = ["evaluate", "--candidate", config["pdf"], "--venue", config["venue"],
            "--year", str(config["year"]), "--model", "desktop:session", "--no-cache",
            "--out", str(root / "report.pdf")]
    if config["refs"]:
        argv.extend(["--refs-dir", config["refs"]])
    args = build_parser().parse_args(argv)
    args.desktop = queue = DesktopEvaluator(root, local_only=bool(config["refs"]))
    previous = Path.cwd()
    os.chdir(root)
    try:
        write_json(root / "status.json", {"state": "running"})
        try:
            code = cmd_evaluate(args)
            state = {0: "complete", 2: "needs_references"}.get(code, "failed")
        except Pending:
            code, state = 0, "needs_reviews"
        pending = [queue.pending[k] for k in sorted(queue.pending)]
        write_json(root / "status.json", dict(state=state, completed=len(queue.done), pending=pending))
        print(f"{state}: {len(queue.done)} completed, {len(pending)} pending. {root / 'status.json'}")
        return code
    except Exception as exc:
        write_json(root / "status.json", dict(state="failed", error=str(exc)))
        raise
    finally:
        os.chdir(previous)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    start = actions.add_parser("start")
    start.add_argument("folder", type=Path)
    start.add_argument("pdf", type=Path)
    start.add_argument("venue")
    start.add_argument("year", type=int)
    start.add_argument("--refs", type=Path)
    actions.add_parser("resume").add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    root = args.folder.resolve()
    if args.action == "start":
        if not args.pdf.is_file() or args.pdf.suffix.lower() != ".pdf":
            parser.error("Please supply an existing PDF")
        if args.refs and not args.refs.is_dir():
            parser.error("--refs requires an existing directory")
        if root.exists():
            parser.error("Use resume for an existing run or select a new directory")
        root.mkdir(parents=True)
        write_json(root / "run.json", dict(pdf=str(args.pdf.resolve()), venue=args.venue, year=args.year,
                                          refs=str(args.refs.resolve()) if args.refs else None))
    return run(root)


if __name__ == "__main__":
    sys.exit(main())

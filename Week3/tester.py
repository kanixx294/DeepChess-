#!/usr/bin/env python3
"""Run your chess bot on the mate puzzles. Standard library only. See GUIDE.pdf."""
import argparse
import csv
import gzip
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def compile_bot(source):
    if not shutil.which("g++"):
        sys.exit("g++ not found. Install it, or pass a compiled bot with --bin.")
    out = HERE / ("chessbot.exe" if sys.platform == "win32" else "chessbot")
    cmd = ["g++", "-std=c++17", "-O2", str(source), "-I", str(HERE), "-o", str(out)]
    print("Compiling:", source.name)
    if subprocess.run(cmd).returncode != 0:
        sys.exit("Compilation failed.")
    return out


def ask(bot, fen, mate, limit):
    """Return (move, error_message)."""
    try:
        r = subprocess.run([str(bot), fen, str(mate)], capture_output=True,
                           text=True, errors="replace", timeout=limit)
    except subprocess.TimeoutExpired:
        return None, "timeout"
    if r.returncode != 0:
        return None, "crash"
    words = r.stdout.split()
    return (words[-1], None) if words else (None, "no output")


def solve(bot, puzzle, limit):
    """Play one puzzle. The opponent uses its longest-lasting defence."""
    node, mate, line = puzzle["tree"], puzzle["mate"], []
    while True:
        move, error = ask(bot, node["fen"], mate, limit)
        if error or move not in node["moves"]:
            status = error or ("no move" if move == "0000" else "wrong move")
            return status, {"fen": node["fen"], "played": move or "-",
                            "expected": " ".join(node["moves"]), "line": " ".join(line)}
        result = node["moves"][move]
        line.append(move)
        if result == 0:  # checkmate delivered
            return "passed", None
        line.append(result["reply"])
        node, mate = result["next"], mate - 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", nargs="?", default=str(HERE / "chess.cpp"), help="your .cpp file")
    p.add_argument("--bin", help="test an already compiled bot")
    p.add_argument("--mate", type=int, choices=[2, 3, 4], help="only mate-in-N puzzles")
    p.add_argument("--limit", type=int, help="only the first N puzzles of each type")
    p.add_argument("--id", type=int, help="only this puzzle")
    p.add_argument("--time", type=float, default=10.0, help="seconds allowed per move (default 10)")
    args = p.parse_args()

    with gzip.open(HERE / "puzzles" / "answer_key.json.gz", "rt") as f:
        puzzles = json.load(f)
    if args.id is not None:
        puzzles = [z for z in puzzles if z["id"] == args.id]
    if args.mate:
        puzzles = [z for z in puzzles if z["mate"] == args.mate]
    if args.limit is not None:
        seen, chosen = {}, []
        for z in puzzles:
            seen[z["mate"]] = seen.get(z["mate"], 0) + 1
            if seen[z["mate"]] <= args.limit:
                chosen.append(z)
        puzzles = chosen
    if not puzzles:
        sys.exit("No puzzles match those options.")

    bot = Path(args.bin).resolve() if args.bin else compile_bot(Path(args.source).resolve())
    if not bot.is_file():
        sys.exit(f"Bot not found: {bot}")

    stats, rows = {}, []
    try:
        for i, z in enumerate(puzzles, 1):
            start = time.perf_counter()
            status, info = solve(bot, z, args.time)
            secs = time.perf_counter() - start
            s = stats.setdefault(z["mate"], {"total": 0, "passed": 0, "time": 0.0})
            s["total"] += 1
            s["time"] += secs
            s["passed"] += status == "passed"
            rows.append({"id": z["id"], "mate": z["mate"], "status": status,
                         "seconds": f"{secs:.3f}", **(info or {})})
            print(f"\r{i}/{len(puzzles)} done, {sum(x['passed'] for x in stats.values())} passed",
                  end="", flush=True)
    except KeyboardInterrupt:
        print("\nStopped early; showing results so far.")

    if not rows:
        return
    with open(HERE / "results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["id", "mate", "status", "seconds", "fen", "played", "expected", "line"])
        w.writeheader()
        w.writerows(rows)

    print(f"\n\n{'Type':<10}{'Passed':>12}{'Score':>9}{'Avg time':>11}")
    for mate, s in sorted(stats.items()):
        frac = f"{s['passed']}/{s['total']}"
        print(f"{'Mate in ' + str(mate):<10}{frac:>12}{100 * s['passed'] / s['total']:>8.1f}%{s['time'] / s['total']:>10.3f}s")
    passed = sum(s["passed"] for s in stats.values())
    total = sum(s["total"] for s in stats.values())
    secs = sum(s["time"] for s in stats.values())
    frac = f"{passed}/{total}"
    print(f"{'Overall':<10}{frac:>12}{100 * passed / total:>8.1f}%{secs / total:>10.3f}s")
    print(f"Total time: {secs:.1f}s. Details in results.csv")
    for r in [r for r in rows if r["status"] != "passed"][:3]:
        print(f"\nPuzzle {r['id']} ({r['status']})\n  FEN: {r['fen']}\n  played: {r['played']}   accepted: {r['expected']}")


if __name__ == "__main__":
    main()

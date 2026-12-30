#!/usr/bin/env python3
"""Run a design team: blind votes between directions, and a gate that a screen must pass."""
import argparse
import json
import pathlib
import random
import shutil

from appkit import Problem, load_json, need, run, save

ASK = {"first": "Do you see the most important thing first?", "clear": "Do you know at once what to do?", "own": "Would you recognise this app without its logo?", "craft": "Do spacing, type and colour look made by one careful hand?", "fit": "Does it fit the brief and the people it is for?"}


def blind(args):
    out, shots = pathlib.Path(args.out), [need(s) for s in args.shots]
    if not 2 <= len(shots) <= 6:
        raise Problem("give 2 to 6 pictures")
    if (out / "key.json").exists():
        raise Problem(f"{out} holds a vote already. Use another --out")
    random.SystemRandom().shuffle(shots)
    out.mkdir(parents=True, exist_ok=True)
    key = {}
    for name, shot in zip("PQRSTU", shots):
        shutil.copy(str(shot), str(out / f"{name}{shot.suffix}"))
        key[name] = str(shot)
    save(out / "key.json", json.dumps(key, indent=2))
    save(out / "ASK.md", "# Vote\n\nLook at each picture for three seconds, then longer. You don't know who made it. Give 1 to 5 for each question, 3 is ordinary, 5 is rare. Name one fault that you can point at for each. Do not open key.json.\n\n" + "\n".join(f"- `{k}`: {v}" for k, v in ASK.items()) + "\n\nSave as `votes-<your name>.json`:\n\n```json\n" + json.dumps({n: dict({k: 3 for k in ASK}, fault="") for n in key}, indent=1) + "\n```\n")
    print(f"{len(shots)} pictures as {', '.join(key)} in {out}. Give {out / 'ASK.md'} and the pictures to at least two fresh agents or people")
    return 0


def tally(args):
    out = pathlib.Path(args.folder)
    key, votes = load_json(out / "key.json"), sorted(out.glob("votes-*.json"))
    if not votes:
        raise Problem(f"no votes-*.json in {out}")
    sums, faults = {n: [] for n in key}, {n: [] for n in key}
    for v in votes:
        data = load_json(v)
        for n in key:
            row = data.get(n) or {}
            points = [row.get(k) for k in ASK]
            if not all(isinstance(x, (int, float)) and 1 <= x <= 5 for x in points):
                raise Problem(f"{v.name}: {n} needs 1 to 5 for {', '.join(ASK)}")
            sums[n].append(sum(points) / len(points))
            if row.get("fault"):
                faults[n].append(str(row["fault"]))
    rank = sorted(key, key=lambda n: -sum(sums[n]) / len(votes))
    for n in rank:
        print(f"{sum(sums[n]) / len(votes):.2f}  {key[n]}  (votes {', '.join(f'{x:.1f}' for x in sums[n])})")
        for f in faults[n]:
            print(f"        fault: {f}")
    a, b = (sum(sums[n]) / len(votes) for n in rank[:2])
    agree = sum(max(key, key=lambda n: sums[n][i]) == rank[0] for i in range(len(votes)))
    print(f"\n{len(votes)} votes, {agree} put the first one first. " + ("Too close to call: let the person choose" if a - b < 0.3 or agree <= len(votes) / 2 else "A clear choice"))
    return 0


def gate(args):
    """Nothing is finished because somebody says so."""
    faults = []
    for path in args.eye:
        path = pathlib.Path(path)
        path = path / "result.json" if path.is_dir() else path
        if not path.is_file():
            faults.append(f"{path}: this screen was never measured")
            continue
        r = load_json(path)
        count = sum(map(len, r.get("must", {}).values()))
        if count:
            faults.append(f"{path.parent.name}: {count} measured faults ({', '.join(r['must'])})")
        code = [pathlib.Path(c) for c in args.code or []]
        newer = [c.name for c in code if c.is_file() and c.stat().st_mtime > path.stat().st_mtime + 1]
        if newer:
            faults.append(f"{path.parent.name}: {', '.join(newer)} changed after the measurement. Measure again")
    if args.critic:
        c = load_json(args.critic)
        for f in c.get("must", []):
            faults.append(f"critic: {f}")
        if not c.get("by") or c.get("by") == c.get("made_by"):
            faults.append("critic: the maker can't be the critic. Put both names in 'by' and 'made_by'")
    else:
        faults.append("no critic has looked at the pictures (--critic)")
    print("\n".join("  OPEN " + f for f in faults) + ("\nNOT READY" if faults else "READY: measured, and approved by someone who did not make it"))
    return 1 if faults else 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="do", required=True)
    a = sub.add_parser("blind", help="mix pictures so that voters don't know who made them")
    a.add_argument("shots", nargs="+")
    a.add_argument("--out", default="vote")
    a = sub.add_parser("tally", help="count the votes")
    a.add_argument("folder")
    a = sub.add_parser("gate", help="is it really finished?")
    a.add_argument("--eye", action="append", required=True, help="folder that sparow-eye made, once for each screen")
    a.add_argument("--code", action="append", help="files of the screen, to see if they changed after measuring")
    a.add_argument("--critic", help='{"by": "critic-1", "made_by": "builder", "must": []}')
    args = p.parse_args()
    return {"blind": blind, "tally": tally, "gate": gate}[args.do](args)


if __name__ == "__main__":
    run(main)

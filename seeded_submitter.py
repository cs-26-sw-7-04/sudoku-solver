"""Reproducible task streams for the auction experiments.

    python seeded_submitter.py generate --seed 1 --preset heavy --out traces/heavy-1.json
    python seeded_submitter.py submit traces/heavy-1.json --url http://localhost:7777 --key sub-key

`generate` writes a trace: tasks with a submit time offset and relative deadline, so the same seed and preset always
give the same trace, and different bidder configurations can be run against an identical one. `submit` replays it
against a house, either in real time or all at once (`--burst`, for runs where the operator opens the auctions).

A bidder prices a task by `flops / (peak_gflops * 1e9 * efficiency)` seconds, so `flops` here is real FLOP.
"""
import argparse
import json
import random
import time
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from generator import Sudoku_gen

# Reference hardware and tariff for budgets: a Jetson Nano as the bidders default to
REF_FLOPS_PER_S = 472e9 * 0.5
REF_MARGINAL_KW = (10 - 2) / 1000
IMPORT_PRICE = 0.30  # currency per kWh
PRICE_UNIT = 1e-6  # currency per auction price unit, by default. Matches the bidders' default --price-unit (1/300 000 kWh)

SIZES = [4, 9, 16, 25]
CPU_MILLIS = [500, 1000, 1500, 2000]
MEMORY_MB = [128, 256, 512, 1024]

# runtime_s: seconds on the reference hardware. deadline_s: slack after the runtime, from submission.
# budget_factor: budget as a multiple of the energy cost at the import price. Below 1 the task is not worth running.
# The house needs about a bidding window plus a tick before a task can start, so slack under ~120 s is tight.
PRESETS = {
    "light": dict(tasks=40, gap_s=(10, 30), runtime_s=(5, 60), slack_s=(300, 900), budget_factor=(2.0, 3.0)),
    "heavy": dict(tasks=200, gap_s=(0.5, 5), runtime_s=(5, 120), slack_s=(300, 900), budget_factor=(2.0, 3.0)),
    "tight": dict(tasks=100, gap_s=(2, 10), runtime_s=(5, 120), slack_s=(90, 240), budget_factor=(2.0, 3.0)),
    "cheap": dict(tasks=100, gap_s=(2, 10), runtime_s=(5, 120), slack_s=(300, 900), budget_factor=(2.0, 1.5)),
    "middle": dict(tasks=100, gap_s=(2, 10), runtime_s=(5, 120), slack_s=(300, 900), budget_factor=(2.0, 3.0)),
    "expensive": dict(tasks=100, gap_s=(2, 10), runtime_s=(5, 120), slack_s=(300, 900), budget_factor=(2.0, 5.0)),
}


def make_task(rng: random.Random, p: dict, price_unit: float = PRICE_UNIT) -> dict:
    """Generate a task request with a random runtime, budget, and Sudoku puzzle.

    `price_unit` (currency per auction unit) only scales the budget, so a seed gives the same tasks at any unit."""

    runtime_s = rng.uniform(*p["runtime_s"])
    cost_units = runtime_s * REF_MARGINAL_KW / 3600 * IMPORT_PRICE / price_unit
    size = rng.choice(SIZES)
    random.seed(rng.random())  # the sudoku generator uses the global random
    sudoku = Sudoku_gen(size)

    return {
        "deadline_in_s": round(runtime_s + rng.uniform(*p["slack_s"]), 1),
        "spec": {
            "image": "harbor.mantarias.com/library/sudoku@sha256:6abe1d25107ff8bfc58f388f222e0b778c5f822660cac8546d197fd8399e0c26",
            "max_budget": max(1, round(cost_units * rng.uniform(*p["budget_factor"]))),
            "resources": {
                "cpu_millis": rng.choice(CPU_MILLIS),
                "memory_mb": rng.choice(MEMORY_MB),
                "gpu": False,
                "flops": round(runtime_s * REF_FLOPS_PER_S),
            },
            "verification": "none",
            "input": {"size": size, "grid": sudoku.grid, "valid": sudoku.is_valid_so_far()},
        },
    }


def generate(args) -> None:
    """Write a trace of tasks to submit, with reproducible randomness."""

    p = {**PRESETS[args.preset], **({"tasks": args.tasks} if args.tasks else {})}
    rng = random.Random(args.seed)
    at_s, tasks = 0.0, []

    for _ in range(p["tasks"]):
        tasks.append({"at_s": round(at_s, 1), **make_task(rng, p, args.price_unit)})
        at_s += rng.uniform(*p["gap_s"])

    with open(args.out, "w") as f:
        # The pricing goes with the trace, so the bidders can be told the same unit (see experiments/run_experiment.py)
        pricing = {"currency_per_unit": args.price_unit, "import_price_per_kwh": IMPORT_PRICE}
        json.dump({"seed": args.seed, "preset": args.preset, "params": p, "pricing": pricing, "tasks": tasks}, f)
    
    print(f"wrote {len(tasks)} tasks over {at_s:.0f}s to {args.out}")


def post(url: str, key: str, spec: dict) -> dict:
    """Post a task to the house and return the response."""

    request = Request(f"{url}/tasks", data=json.dumps(spec).encode(), method="POST",
                      headers={"Content-Type": "application/json", "X-API-Key": key})
    
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def submit(args) -> None:
    """submit the tasks in a trace to a house, either in real time or all at once."""

    with open(args.trace) as f:
        trace = json.load(f)

    started = time.monotonic()
    submitted = []

    for index, item in enumerate(trace["tasks"]):
        #if not args.burst:
            #time.sleep(max(0.0, item["at_s"] / args.speed - (time.monotonic() - started)))
        deadline = datetime.now(timezone.utc) + timedelta(seconds=item["deadline_in_s"])
        
        try:
            task = post(args.url, args.key, {**item["spec"], "deadline": deadline.isoformat()})
        except HTTPError as error:
            print(f"task {index}: HTTP {error.code} {error.read()[:200]!r}")
            continue
        
        submitted.append({"index": index, "task_id": task["task_id"], "submitted_at": task["submitted_at"]})
        print(f"task {index}: {task['task_id']} budget {item['spec']['max_budget']}")
    
    if args.ids_out:
        with open(args.ids_out, "w") as f:
            json.dump(submitted, f)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="Write a trace")
    g.add_argument("--seed", type=int, required=True)
    g.add_argument("--preset", choices=PRESETS, default="light")
    g.add_argument("--tasks", type=int, help="Override the preset's number of tasks")
    g.add_argument("--price-unit", type=float, default=PRICE_UNIT,
                   help="Currency per auction price unit; budgets are integers in this unit. Bidders must use "
                        "--price-unit = this / %s kWh" % IMPORT_PRICE)
    g.add_argument("--out", required=True)
    g.set_defaults(run=generate)
    
    s = sub.add_parser("submit", help="Replay a trace against a house")
    s.add_argument("trace")
    s.add_argument("--url", default="http://localhost:7777")
    s.add_argument("--key", default="sub-key")
    s.add_argument("--burst", action="store_true", help="Submit everything now instead of at the trace's times")
    s.add_argument("--speed", type=float, default=1.0, help="Replay faster than real time (deadlines stay real)")
    s.add_argument("--ids-out", help="Write the submitted task ids here")
    s.set_defaults(run=submit)
    
    args = ap.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
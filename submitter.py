import json
import random
import time
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen

from generator import *

sizes = [4,9,16,25,36,49,64,81]
budgets = [25, 50, 100, 150, 200]
cpu_millis_values = [500, 1000, 1500, 2000]
memory_values = [128, 256, 512, 1024]
flops_values = [2 * 10**12, 10**13, 5 * 10**13, 14 * 10**13]
deadline_minutes = [2, 5, 10, 15] # Change me



while True:
    size = random.choice(sizes)
    max_budget = random.choice(budgets)
    cpu_millis = random.choice(cpu_millis_values)
    memory_mb = random.choice(memory_values)
    flops = random.choice(flops_values)
    deadline = datetime.now(timezone.utc) + timedelta(minutes=random.choice(deadline_minutes))
    print(size)
    sudoku = Sudoku_gen(size)

    payload = {
        "image": "harbor.mantarias.com/library/sudoku@sha256:6abe1d25107ff8bfc58f388f222e0b778c5f822660cac8546d197fd8399e0c26", # Image uri
        "deadline": deadline.isoformat(),
        "max_budget": max_budget,
        "resources": {
            "cpu_millis": cpu_millis,
            "memory_mb": memory_mb,
            "gpu": False,
            "flops": flops,
        },
        "verification": "none",
        "input": {
            # sudoku stuff
            "size": size,
            "grid": sudoku.grid,
            "valid": sudoku.is_valid_so_far()

        },
    }

    request = Request(
        "http://localhost:7777/tasks",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-API-Key": "sub-key",
        },
        method="POST",
    )

    with urlopen(request, timeout=30) as response:
        print(f"Result submitted: HTTP {response.status}")
        print(f"Response: {response.read().decode()}")
    wait_seconds = random.uniform(0.5, 2.0)
    print(f"waiting {wait_seconds:.1f} secs")
    time.sleep(wait_seconds)
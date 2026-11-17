import json
import random
import time
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen

from generator import *

sizes = [1,2,3,4]
budgets = [25, 50, 100, 150, 200]
cpu_millis_values = [500, 1000, 1500, 2000]
memory_values = [128, 256, 512, 1024]
flops_values = [1, 5, 10, 25, 50]
deadline_minutes = [15, 30, 60, 120]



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
        "image": "", # what should be the habour link for the image.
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
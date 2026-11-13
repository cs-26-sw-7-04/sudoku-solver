import json
import random
import time
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen

from generator import *

sizes = [4,9,16,25,36,49,64,81,100]
random.seed()



while True:
    size = sizes[random.randint(0, len(sizes)-1)]
    print(size)
    sudoku = Sudoku_gen(size)

    payload = {
        "image": "", # what should be the habour link for the image.
        "deadline": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(), # 1 hour forwrd in UTC
        "max_budget": 100, #credits
        "resources": {
            "cpu_millis": 1000, # 1 CPU
            "memory_mb": 100, # 100 MB
            "gpu": False,
            "flops": 10, # Our "unit" of work ~ish
        },
        "verification": "none",

        # sudoku stuff
        "size": size,
        "task": sudoku.grid,
        "valid": sudoku.is_valid_so_far()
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
    print("waiting 1 secs")
    time.sleep(1)
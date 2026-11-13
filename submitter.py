import json
import random
import time
from urllib.request import Request, urlopen

from generator import *

sizes = [4,9,16,25,36,49,64,81,100]
random.seed()



while True:
    size = sizes[random.randint(0, len(sizes)-1)]
    print(size)
    sudoku = Sudoku_gen(size)

    payload = {
        "size": size,
        "task": sudoku.grid,
        "valid": sudoku.is_valid_so_far()
    }

    request = Request(
        "localhost:7777/tasks",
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
    print("waiting 3600 secs")
    time.sleep(10)
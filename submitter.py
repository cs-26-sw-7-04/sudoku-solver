from urllib.request import Request, urlopen
import json
import os
import time
import random,math
from generator import *
sizes = [4,9,16,25,36,49,64,81,100]
seed = random.seed()


while (True):

    size = sizes[random.randint(0, len(sizes)-1)]
    print(size)
    sudoku = Sudoku_gen(size)

    result = {
        "size": size,
        "task": sudoku.grid,
        "valid": sudoku.is_valid_so_far()
    }

    request = Request(
        "https://webhook.site/1fde4ff9-794e-4497-bc2b-c00c69981714",
        data=json.dumps(result).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=30) as response:
        print(f"Result submitted: HTTP {response.status}")
    print("waiting 3600 secs")
    time.sleep(10)
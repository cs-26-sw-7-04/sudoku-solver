import json
import os
from urllib.request import Request, urlopen

from script import Sudoku

# Fetch the job.
with urlopen(os.environ["JOB_URL"], timeout=30) as response:
    job = json.load(response)

# Compute the solution.
sudoku = Sudoku(job["grid"])
sudoku.solve()
# Submit the result.
result = {
    "task_id": job["task_id"],
    "solution": sudoku.grid,
    "valid": sudoku.is_valid_so_far(),
    "solved": sudoku.is_solved()
}

request = Request(
    os.environ["RESULT_ENDPOINT"],
    data=json.dumps(result).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)

with urlopen(request, timeout=30) as response:
    print(f"Result submitted: HTTP {response.status}")
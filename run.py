import json
import os
import time
from urllib.request import Request, urlopen

from script import Sudoku

api_key = os.environ.get("AUCTION_API_KEY")
headers = {"X-API-Key": api_key} if api_key else {}
job_url = os.environ["JOB_URL"]
result_endpoint = os.environ["RESULT_ENDPOINT"]


def log(message: str) -> None:
    print(f"[sudoku-worker] {message}", flush=True)


started_at = time.monotonic()
log(f"starting; job_url={job_url}; result_endpoint={result_endpoint}")
log(f"API key configured: {bool(api_key)}")

# Fetch the private task input from the auction house.
log("fetching task input")
with urlopen(Request(job_url, headers=headers), timeout=30) as response:
    job = json.load(response)
log(f"received task {job['task_id']}")
log(f"task input: {json.dumps(job, separators=(',', ':'))}")

# Compute the solution.
sudoku = Sudoku(job["grid"])
log(f"solving {len(sudoku.grid)}x{len(sudoku.grid)} Sudoku")
solve_started_at = time.monotonic()
sudoku.solve()
solve_seconds = time.monotonic() - solve_started_at
log(f"solve finished in {solve_seconds:.3f}s")
# Submit the result.
result = {
    "task_id": job["task_id"],
    "result": {
        "solution": sudoku.grid,
        "valid": sudoku.is_valid_so_far(),
        "solved": sudoku.is_solved(),
    },
}
log(
    f"result: solved={result['result']['solved']}; "
    f"valid={result['result']['valid']}; size={len(result['result']['solution'])}"
)
log(f"result payload: {json.dumps(result, separators=(',', ':'))}")

request = Request(
    result_endpoint,
    data=json.dumps(result).encode("utf-8"),
    headers={"Content-Type": "application/json", **headers},
    method="POST",
)

log("posting result")
with urlopen(request, timeout=30) as response:
    response_body = response.read().decode("utf-8")
    log(f"result submitted: HTTP {response.status}; response={response_body}")
log(f"finished in {time.monotonic() - started_at:.3f}s")
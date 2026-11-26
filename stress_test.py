import logging
import random
from datetime import datetime, timedelta, timezone

from generator import Sudoku_gen
from locust import HttpUser, events, task


SIZES = [4, 9, 16, 25]
BUDGETS = [25, 50, 100, 150, 200]
CPU_MILLIS = [500, 1000, 1500, 2000]
MEMORY_MB = [128, 256, 512, 1024]
FLOPS = [100000000, 500000000, 1000000000, 2500000000, 50000000000]
DEADLINE_MINUTES = [2, 5, 10, 15]


class TaskUser(HttpUser):
    host = "http://localhost:7777"

    @task
    def create_task(self):
        size = random.choice(SIZES)
        sudoku = Sudoku_gen(size)
        deadline = datetime.now(timezone.utc) + timedelta(
            minutes=random.choice(DEADLINE_MINUTES)
        )

        payload = {
            "image": "harbor.mantarias.com/library/sudoku@sha256:6abe1d25107ff8bfc58f388f222e0b778c5f822660cac8546d197fd8399e0c26",
            "deadline": deadline.isoformat(),
            "max_budget": random.choice(BUDGETS),
            "resources": {
                "cpu_millis": random.choice(CPU_MILLIS),
                "memory_mb": random.choice(MEMORY_MB),
                "gpu": False,
                "flops": random.choice(FLOPS),
            },
            "verification": "none",
            "input": {
                "size": size,
                "grid": sudoku.grid,
                "valid": sudoku.is_valid_so_far(),
            },
        }

        headers = {
            "Content-Type": "application/json",
            "X-API-Key": "sub-key",
        }

        with self.client.post(
            "/tasks",
            json=payload,
            headers=headers,
            catch_response=True,
        ) as response:
            if response.status_code != 201:
                response.failure(f"Expected 201, got {response.status_code}")


@events.quitting.add_listener
def check_thresholds(environment, **kwargs):
    stats = environment.stats.total
    if stats.fail_ratio > 0.01:
        logging.error(f"Test failed: failure rate {stats.fail_ratio:.2%} > 1%")
        environment.process_exit_code = 1
    elif stats.get_response_time_percentile(0.95) > 500:
        logging.error(
            f"Test failed: p95 response time {stats.get_response_time_percentile(0.95)}ms > 500ms"
        )
        environment.process_exit_code = 1

import time
from collections import deque
from statistics import mean, stdev


BASELINE_WINDOW_SECONDS = 1800  # 30 minutes
RECALCULATION_INTERVAL = 60     # every 60 seconds


class BaselineEngine:
    def __init__(self):
        # Store per-second request counts
        self.per_second_counts = deque()

        self.current_second = int(time.time())
        self.current_count = 0

        self.last_recalculation = time.time()

        self.current_mean = 0
        self.current_stddev = 0

    def add_request(self):
        """
        Called for every incoming request
        """
        now = int(time.time())

        if now == self.current_second:
            self.current_count += 1
        else:
            # Save previous second
            self.per_second_counts.append(self.current_count)

            self.current_second = now
            self.current_count = 1

            self._evict_old_data()

    def _evict_old_data(self):
        """
        Keep only last 30 minutes (1800 seconds)
        """
        while len(self.per_second_counts) > BASELINE_WINDOW_SECONDS:
            self.per_second_counts.popleft()

    def should_recalculate(self) -> bool:
        return (time.time() - self.last_recalculation) >= RECALCULATION_INTERVAL

    def recalculate(self):
        """
        Compute mean and standard deviation (ignoring idle seconds)
        """
        if len(self.per_second_counts) < 10:
            return

        try:
            # ✅ Filter out zero-traffic seconds
            filtered_data = [x for x in self.per_second_counts if x > 0]

            if len(filtered_data) < 5:
                return

            self.current_mean = mean(filtered_data)

            if len(filtered_data) > 1:
                self.current_stddev = stdev(filtered_data)
            else:
                self.current_stddev = 0

            self.last_recalculation = time.time()

        except Exception:
            pass

    def get_baseline(self):
        """
        Return baseline including current second (real-time view)
        """
        try:
            # Include current second
            data = list(self.per_second_counts) + [self.current_count]

            # ✅ Filter zeros here too
            filtered_data = [x for x in data if x > 0]

            if len(filtered_data) < 5:
                return {"mean": 0, "stddev": 0}

            avg = sum(filtered_data) / len(filtered_data)

            variance = sum((x - avg) ** 2 for x in filtered_data) / len(filtered_data)
            std_dev = variance ** 0.5

            return {
                "mean": avg,
                "stddev": std_dev
            }

        except Exception:
            return {"mean": 0, "stddev": 0}

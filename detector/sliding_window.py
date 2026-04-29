from collections import deque, defaultdict
import time
from typing import Dict


WINDOW_SIZE_SECONDS = 60


class SlidingWindow:
    def __init__(self):
        # Global request timestamps
        self.global_requests = deque()

        # Per-IP request timestamps
        self.ip_requests: Dict[str, deque] = defaultdict(deque)

    def _evict_old_requests(self, current_time: float):
        """
        Remove requests older than 60 seconds
        """

        # Global cleanup
        while self.global_requests and self.global_requests[0] < current_time - WINDOW_SIZE_SECONDS:
            self.global_requests.popleft()

        # Per-IP cleanup
        for ip in list(self.ip_requests.keys()):
            ip_queue = self.ip_requests[ip]

            while ip_queue and ip_queue[0] < current_time - WINDOW_SIZE_SECONDS:
                ip_queue.popleft()

            # Remove empty IP queues (memory cleanup)
            if not ip_queue:
                del self.ip_requests[ip]

    def add_request(self, source_ip: str):
        """
        Add a new request to tracking
        """
        current_time = time.time()

        # Add to global queue
        self.global_requests.append(current_time)

        # Add to per-IP queue
        self.ip_requests[source_ip].append(current_time)

        # Clean old entries
        self._evict_old_requests(current_time)

    def get_global_rate(self) -> int:
        """
        Total requests in last 60 seconds
        """
        current_time = time.time()
        self._evict_old_requests(current_time)
        return len(self.global_requests)

    def get_ip_rate(self, source_ip: str) -> int:
        """
        Requests from a specific IP in last 60 seconds
        """
        current_time = time.time()
        self._evict_old_requests(current_time)
        return len(self.ip_requests.get(source_ip, []))

    def get_top_ips(self, limit: int = 10):
        """
        Return top IPs by request volume
        """
        ip_counts = {
            ip: len(queue)
            for ip, queue in self.ip_requests.items()
        }

        return sorted(ip_counts.items(), key=lambda x: x[1], reverse=True)[:limit]

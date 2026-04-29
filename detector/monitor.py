import json
import time
from typing import Generator, Dict
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE_PATH = os.path.join(BASE_DIR, "../nginx/logs/hng-access.log")


def follow_log(file_path: str) -> Generator[str, None, None]:
    with open(file_path, "r") as log_file:
        log_file.seek(0, 2)  # start at end of file

        while True:
            line = log_file.readline()

            if not line:
                time.sleep(0.1)
                yield ""   # ✅ keep loop alive even without logs
                continue

            yield line.strip()


def parse_log_line(line: str) -> Dict:
    try:
        data = json.loads(line)

        raw_forwarded_ip = data.get("source_ip")
        remote_ip = data.get("remote_addr")

        raw_forwarded_ip = raw_forwarded_ip.strip() if raw_forwarded_ip else ""
        remote_ip = remote_ip.strip() if remote_ip else ""

        source_ip = None

        if raw_forwarded_ip and raw_forwarded_ip.lower() != "null":
            source_ip = raw_forwarded_ip.split(",")[0].strip()
        elif remote_ip and remote_ip.lower() != "null":
            source_ip = remote_ip

        if not source_ip:
            return {}

        return {
            "source_ip": source_ip,
            "timestamp": data.get("timestamp"),
            "method": data.get("method"),
            "path": data.get("path"),
            "status": data.get("status"),
            "response_size": data.get("response_size"),
        }

    except json.JSONDecodeError:
        return {}


def stream_logs() -> Generator[Dict, None, None]:
    for line in follow_log(LOG_FILE_PATH):
        if not line:
            yield {}   # ✅ propagate empty event
            continue

        parsed = parse_log_line(line)

        if parsed:
            yield parsed

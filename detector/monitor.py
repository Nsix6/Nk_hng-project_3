import json
import time
from typing import Generator, Dict

# ✅ FIXED PATH FOR DOCKER
LOG_FILE_PATH = "/app/nginx/logs/hng-access.log"


def follow_log(file_path: str) -> Generator[str, None, None]:
    """
    Continuously follow a log file (like tail -f)
    """
    with open(file_path, "r") as log_file:
        log_file.seek(0, 2)  # move to end of file

        while True:
            line = log_file.readline()

            if not line:
                time.sleep(0.1)
                continue

            yield line.strip()


def parse_log_line(line: str) -> Dict:
    """
    Parse JSON log line and extract relevant fields
    """
    try:
        data = json.loads(line)

        raw_forwarded_ip = data.get("source_ip")
        remote_ip = data.get("remote_addr")

        # Normalize values
        raw_forwarded_ip = raw_forwarded_ip.strip() if raw_forwarded_ip else ""
        remote_ip = remote_ip.strip() if remote_ip else ""

        source_ip = None

        # Prefer forwarded IP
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
        # Ignore bad lines (like "test" in your logs)
        return {}


def stream_logs() -> Generator[Dict, None, None]:
    """
    Yield parsed log entries continuously
    """
    while True:
        try:
            for line in follow_log(LOG_FILE_PATH):
                parsed = parse_log_line(line)

                if parsed:
                    yield parsed

        except FileNotFoundError:
            # Wait until log file exists (important for Docker startup timing)
            print("Waiting for log file...")
            time.sleep(1)

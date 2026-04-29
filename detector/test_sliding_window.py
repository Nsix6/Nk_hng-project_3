import time
from sliding_window import SlidingWindow
from monitor import stream_logs


def main():
    window = SlidingWindow()

    print("Starting sliding window test...\n")

    log_stream = stream_logs()

    while True:
        try:
            log = next(log_stream)

            ip = log["source_ip"]
            window.add_request(ip)

        except StopIteration:
            pass

        # Always print stats (even if no new logs)
        global_rate = window.get_global_rate()

        print(f"Global Rate: {global_rate}")

        time.sleep(1)


if __name__ == "__main__":
    main()

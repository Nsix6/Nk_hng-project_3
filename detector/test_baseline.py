import time
from monitor import stream_logs
from sliding_window import SlidingWindow
from baseline import BaselineEngine


def main():
    window = SlidingWindow()
    baseline = BaselineEngine()

    print("Starting baseline test...\n")

    for log in stream_logs():
        ip = log["source_ip"]

        # Update systems
        window.add_request(ip)
        baseline.add_request()

        # Recalculate every 60 seconds
        if baseline.should_recalculate():
            baseline.recalculate()

            stats = baseline.get_baseline()

            print(f"\nBaseline Updated:")
            print(f"Mean: {stats['mean']:.2f}")
            print(f"StdDev: {stats['stddev']:.2f}\n")


if __name__ == "__main__":
    main()

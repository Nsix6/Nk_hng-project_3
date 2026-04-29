from sliding_window import SlidingWindow
from baseline import BaselineEngine
from detector import AnomalyDetector
from blocker import IPBlocker
from monitor import stream_logs
from slack_notifier import send_slack_message
from metrics_server import start_metrics_server, METRICS

import json
import time


def main():
    window = SlidingWindow()
    baseline = BaselineEngine()
    detector = AnomalyDetector()
    blocker = IPBlocker()

    
    start_metrics_server()

    print("Starting detection + blocking test...\n")

    for log in stream_logs():

        # Always run unban logic
        blocker.unblock_expired_ips()

        # Handle empty log events
        if not log:
            continue

        print(log)

        ip = log["source_ip"]

        window.add_request(ip)
        baseline.add_request()

        if baseline.should_recalculate():
            baseline.recalculate()

        stats = baseline.get_baseline()
        mean = stats["mean"]
        stddev = stats["stddev"]

        # ✅ AUDIT LOG — BASELINE UPDATE
        print(json.dumps({
            "event": "BASELINE_UPDATE",
            "mean": round(mean, 2),
            "stddev": round(stddev, 2),
            "timestamp": int(time.time())
        }))

        # ------------------------
        # GLOBAL DETECTION
        # ------------------------
        global_rate = window.get_global_rate()

    
        METRICS["global_rate"] = global_rate
        METRICS["mean"] = mean
        METRICS["stddev"] = stddev
        METRICS["blocked_ips"] = len(blocker.banned_ips)

        global_anomaly, reason, value = detector.is_anomalous(
            global_rate, mean, stddev
        )

        if global_anomaly and detector.should_alert():
            print("\n🚨 GLOBAL ANOMALY DETECTED")
            print(f"Rate: {global_rate}")
            print(f"Mean: {mean:.2f}, StdDev: {stddev:.2f}")
            print(f"Reason: {reason}, Value: {value}\n")

            send_slack_message(
                f"🚨 GLOBAL ANOMALY DETECTED\n"
                f"Rate: {global_rate}\n"
                f"Mean: {mean:.2f}\n"
                f"StdDev: {stddev:.2f}"
            )

        # ------------------------
        # PER-IP DETECTION
        # ------------------------
        ip_rate = window.get_ip_rate(ip)

        ip_anomaly, reason, value = detector.is_anomalous(
            ip_rate, mean, stddev
        )

        if ip_anomaly and not blocker.is_blocked(ip):
            blocked = blocker.block_ip(ip, reason, ip_rate, mean)

            if blocked:
                send_slack_message(
                    f"🔥 IP BLOCKED\n"
                    f"IP: {ip}\n"
                    f"Reason: {reason}\n"
                    f"Rate: {ip_rate}\n"
                    f"Baseline: {mean:.2f}"
                )

                print("DEBUG LOG:", log)
                print(f"[BAN] {ip}")


if __name__ == "__main__":
    main()

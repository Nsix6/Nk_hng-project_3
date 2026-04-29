import subprocess
import time
import json


class IPBlocker:
    def __init__(self):
        self.banned_ips = {}

    def log_event(self, event_type, data):
        log = {
            "event": event_type,
            "timestamp": int(time.time()),
            **data
        }
        print(json.dumps(log))

    def block_ip(self, ip, reason, rate, baseline):
        if ip in self.banned_ips:
            return False

        try:
            subprocess.run(
                ["sudo", "iptables", "-I", "DOCKER-USER", "-s", ip, "-j", "DROP"],
                check=True
            )

            self.banned_ips[ip] = {
                "banned_at": time.time(),
                "duration": 600  # 10 minutes
            }

            # 🔥 AUDIT LOG (BAN)
            self.log_event("BAN", {
                "ip": ip,
                "reason": reason,
                "rate": rate,
                "baseline": round(baseline, 2)
            })

            # 🔔 SLACK NOTIFICATION (BAN)
            try:
                from slack_notifier import send_slack_message

                send_slack_message(
                    f"🔥 IP BLOCKED\n"
                    f"IP: {ip}\n"
                    f"Reason: {reason}\n"
                    f"Rate: {rate}\n"
                    f"Baseline: {round(baseline, 2)}"
                )
            except Exception as e:
                print(f"Slack error (ban): {e}")

            return True

        except Exception as e:
            print(f"Error blocking IP {ip}: {e}")
            return False

    def unblock_expired_ips(self):
        now = time.time()
        to_remove = []

        for ip, data in self.banned_ips.items():
            if now - data["banned_at"] > data["duration"]:
                try:
                    subprocess.run(
                        ["sudo", "iptables", "-D", "DOCKER-USER", "-s", ip, "-j", "DROP"],
                        check=True
                    )

                    # 🔓 AUDIT LOG (UNBAN)
                    self.log_event("UNBAN", {
                        "ip": ip
                    })

                    # 🔔 SLACK NOTIFICATION (UNBAN)
                    try:
                        from slack_notifier import send_slack_message

                        send_slack_message(
                            f"🔓 IP UNBLOCKED\nIP: {ip}"
                        )
                    except Exception as e:
                        print(f"Slack error (unban): {e}")

                    to_remove.append(ip)

                except Exception as e:
                    print(f"Error unblocking IP {ip}: {e}")

        for ip in to_remove:
            del self.banned_ips[ip]

    def is_blocked(self, ip):
        return ip in self.banned_ips

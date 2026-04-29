from sliding_window import SlidingWindow
from monitor import stream_logs


def main():
    window = SlidingWindow()

    print("Starting sliding window test...\n")

    for log in stream_logs():
        ip = log["source_ip"]

        window.add_request(ip)

        global_rate = window.get_global_rate()
        ip_rate = window.get_ip_rate(ip)

        print(f"IP: {ip} | IP Rate: {ip_rate} | Global Rate: {global_rate}")


if __name__ == "__main__":
    main()

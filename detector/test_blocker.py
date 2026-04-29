for log in stream_logs():
    ip = log["source_ip"]

    blocker.cleanup_expired_bans()   # 🔥 add this

    is_anomaly, reason, value = detector.is_anomalous(ip)

    if is_anomaly:
        blocker.block_ip(ip, reason, value, detector.get_baseline())

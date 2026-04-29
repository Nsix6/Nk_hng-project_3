import time

Z_SCORE_THRESHOLD = 3.0
MULTIPLIER_THRESHOLD = 5.0


class AnomalyDetector:
    def __init__(self):
        self.last_alert_time = 0   # cooldown tracker

    def calculate_z_score(self, current_rate, mean, stddev):
        if stddev == 0:
            return 0
        return (current_rate - mean) / stddev

    def is_anomalous(self, current_rate, mean, stddev):
        if mean == 0:
            return False, None, None

        z_score = self.calculate_z_score(current_rate, mean, stddev)

        if z_score > Z_SCORE_THRESHOLD:
            return True, "z_score", z_score

        if current_rate > (MULTIPLIER_THRESHOLD * mean):
            return True, "multiplier", current_rate

        return False, None, None

    def should_alert(self):
        now = time.time()
        if now - self.last_alert_time > 5:
            self.last_alert_time = now
            return True
        return False


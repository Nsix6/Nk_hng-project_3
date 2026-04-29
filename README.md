https://github.com/Nsix6/Nk_hng-project_3#Real-Time Anomaly Detection & Auto-Blocking System

## 🔗 Live Server

* **Server IP:** http://98.84.7.0
* **Metrics Dashboard:** Not implemented (logs + Slack used for monitoring)

---

## ⚠️ IMPORTANT (GRADING REQUIREMENT)

Before running the system, ensure you pull the latest images:

```
docker compose pull && docker compose up -d
```

Failure to run this may result in outdated containers and affect grading.

---

## 🧠 Overview

This project is a real-time anomaly detection system that monitors Nginx access logs, learns normal traffic behavior, detects abnormal spikes, and automatically blocks malicious IPs using `iptables`.

It simulates a lightweight intrusion detection and response system without relying on external tools like Fail2Ban.

---

## ⚙️ Tech Stack

### Language: Python

**Why Python?**

* Fast prototyping
* Simple file handling for real-time log streaming
* Strong ecosystem (`requests`, `dotenv`)
* Easy system-level interaction (`subprocess` for iptables)

---

### Infrastructure

* Nginx (log source)
* Docker (Nextcloud + Nginx)
* AWS EC2 (Ubuntu) minimum 2 vCPU, 2 GB RAM

---

## 🔄 Sliding Window (Traffic Measurement)

The sliding window uses a **deque (double-ended queue)** to store request timestamps.

### How it works:

* Each incoming request timestamp is added
* Old timestamps (outside window, e.g. 60 seconds) are removed
* Only recent requests are kept

### Metrics computed:

* **Global rate** → total requests in window
* **Per-IP rate** → requests from a single IP

---

## 📊 Baseline (Learning Normal Traffic)

The system continuously learns what “normal traffic” looks like.

### It calculates:

* Mean (average traffic)
* Standard deviation (variation)

### Key properties:

* Uses rolling data
* Recalculates periodically
* Includes floor values to avoid zero errors

---

## 🚨 Detection Logic

Two independent rules are used:

### 1. Z-Score Detection

```
z = (current_rate - mean) / stddev
```

If:

* z > 3 → anomaly detected

---

### 2. Multiplier Detection

If:

```
current_rate > 5 × mean
```

→ anomaly detected

---

### Final Decision

If **either rule triggers**, the system flags an anomaly.

---

## 🔥 IP Blocking (iptables)

When an IP exceeds thresholds:

```
iptables -I DOCKER-USER -s <IP> -j DROP
```

---

### Why DOCKER-USER?

* Docker traffic flows through the FORWARD chain
* DOCKER-USER is the correct interception point for container traffic

---

## 🔓 Automatic Unblocking

Each IP is blocked for **10 minutes**.

After expiration:

```
iptables -D DOCKER-USER -s <IP> -j DROP
```

---

## 🧾 Audit Logging

The system logs all security events in structured format:

```
{"event":"BAN","ip":"...","timestamp":...}
{"event":"UNBAN","ip":"...","timestamp":...}
{"event":"BASELINE_UPDATE","mean":...,"stddev":...}
```

This enables traceability and easy debugging.

---

## 📢 Slack Notifications

Alerts are sent for:

* Global anomaly detection
* IP blocking
* IP unblocking

This enables real-time monitoring without watching the terminal.

---

## 🚀 Setup Instructions

### 1. Update system

```
sudo apt update
```

---

### 2. Install dependencies

```
sudo apt install docker.io docker-compose python3 python3-pip -y
```

---

### 3. Clone repository

```
git clone <your-repo-url>
cd hng-project
```

---

### 4. Pull latest images (REQUIRED)

```
docker compose pull
```

---

### 5. Start services

```
docker compose up -d
```

---

### 6. Install Python packages

```
pip3 install requests python-dotenv
```

---

### 7. Run detector

```
python3 detector/test_detector.py
```

---

### 8. Simulate attack

```
for i in {1..300}; do curl http://98.84.7.0 & done
```

---

## 📈 Baseline Visualization

To generate the baseline graph:

* Log mean values over time
* Plot using Excel or Google Sheets
* Ensure at least two distinct traffic conditions (normal vs spike)

---

## ⚠️ Notes

* Detection logic is fully custom (no Fail2Ban)
* Sliding window is real-time (not per-minute counters)
* No external rate-limiting libraries used
* All thresholds are configurable

---

## 🔗 Blog Post

https://medium.com/p/f0ec318c258b?postPublishedType=initial

---

## 📦 Repository

https://github.com/Nsix6/Nk_hng-project_3

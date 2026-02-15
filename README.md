# 🛡️ Infrastructure Health Monitor

> *"In banking, one second of downtime costs millions. This tool ensures that second never comes."*

---

## 🚀 About The Project

A Python-based **Infrastructure Monitoring** tool simulating real-world **Site Reliability Engineering (SRE)** and **Network Operations Center (NOC)** workflows in enterprise banking environments.

---

## ⚡ Features

| Feature | What It Does | Industry Term |
|---|---|---|
| **Config-driven targets** | Servers loaded from `config.json`, not hardcoded | Separation of Concerns |
| **Live uptime check** | HTTP status validation per endpoint | Synthetic Monitoring |
| **Latency measurement** | Response time in ms with 3-tier thresholds | SLA Compliance |
| **Discord/Slack alerts** | Webhook POST on CRITICAL events | Incident Response |
| **Audit logging** | Every event timestamped to log file | Compliance / SIEM Feed |
| **Docker container** | Runs identically on any machine | DevOps / Containerisation |

### Latency Thresholds
- 🟢 `< 800 ms` → FAST (within SLA)
- 🟡 `800–2000 ms` → SLOW (warning)
- 🔴 `> 2000 ms` → CRITICAL LATENCY

---

## 🛠️ Technologies

`Python 3.11` · `Requests` · `Colorama` · `Docker` · `Discord Webhooks`

---

## 💻 Run Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run
python monitor.py
```

## 🐳 Run with Docker (Recommended)

```bash
# Build image
docker build -t infra-monitor .

# Run container
docker run infra-monitor
```

No Python installation required. Runs identically on any OS or server.

---

## ⚙️ Configuration (`config.json`)

Add or remove targets without touching any code:

```json
{
  "settings": {
    "timeout_sec": 5,
    "latency_warn_ms": 800,
    "latency_crit_ms": 2000,
    "discord_webhook_url": "https://discord.com/api/webhooks/YOUR_WEBHOOK"
  },
  "targets": [
    { "name": "JPMorgan",      "url": "https://www.jpmorganchase.com" },
    { "name": "Google DNS",  "url": "https://dns.google" }
  ]
}
```

To enable Discord alerts, paste your webhook URL into `discord_webhook_url`.

---

## 📊 Sample Output

```
╔══════════════════════════════════════════════════╗
║   INFRASTRUCTURE HEALTH MONITOR                  ║
║   Run time : 2025-07-14 09:32:11                 ║
║   Targets  : 4   (from config.json)              ║
╚══════════════════════════════════════════════════╝

  ONLINE   JPMorgan           | HTTP 200 | Latency: 312 ms  [FAST]
  ONLINE   Google DNS           | HTTP 200 | Latency: 54 ms   [FAST]
  ONLINE   Cloudflare DNS       | HTTP 200 | Latency: 29 ms   [FAST]
  CRITICAL Local Service        | UNREACHABLE
  Discord alert sent: Local Service

  ── SUMMARY ──────────────────────────────────────────
  Total checked : 4
  Online        : 3
  Critical/Down : 1

  Audit log saved to: system_health_log.txt
```

---

## 📁 Project Structure

```
Infrastructure-Health-Monitor/
├── monitor.py            # Core monitoring engine
├── config.json           # Target servers & thresholds (no hardcoding)
├── Dockerfile            # Container definition
├── requirements.txt      # Python dependencies
├── system_health_log.txt # Auto-generated audit log
└── README.md
```

---

## 🏗️ Real-World Mapping

| This Project | Production Equivalent |
|---|---|
| `config.json` targets | CMDB / Service Registry |
| Latency thresholds | SLA breach detection |
| Discord webhook | PagerDuty / OpsGenie alert |
| Audit log file | SIEM feed / compliance record |
| Docker container | Kubernetes deployment |

---

*Created by **Akif Şahin** — Aspiring Infrastructure & Network Operations Analyst*

"""
Infrastructure Health Monitor
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Features:
  • Config-driven targets (config.json) — no hardcoded values
  • Latency measurement with 3-tier thresholds
  • Discord webhook alerts on CRITICAL events
  • Structured audit logging
  • Docker-ready (no local Python required)

Author : Akif Şahin — Aspiring Infrastructure Analyst
"""

import json
import os
import sys
import requests
import time
from datetime import datetime
from colorama import Fore, Style, init

# ── INIT ───────────────────────────────────────────────────────
init()
CONFIG_FILE = "config.json"


# ── 1. CONFIG LOADER (Separation of Concerns) ──────────────────
def load_config(path: str = CONFIG_FILE) -> dict:
    """
    Load targets and settings from an external JSON file.
    Zero code changes needed to add/remove servers — just edit config.json.
    This is how real infrastructure tools work.
    """
    if not os.path.exists(path):
        print(f"{Fore.RED}[ERROR] Config file not found: {path}{Style.RESET_ALL}")
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        config = json.load(f)

    if "targets" not in config or "settings" not in config:
        print(f"{Fore.RED}[ERROR] Invalid config.json structure.{Style.RESET_ALL}")
        sys.exit(1)

    return config


# ── 2. DISCORD ALERT (Incident Response) ───────────────────────
def send_discord_alert(webhook_url: str, target_name: str, reason: str) -> None:
    """
    Fire a critical alert to a Discord channel via webhook.
    In production this pattern maps directly to PagerDuty / Slack / OpsGenie.
    Silently skipped when no webhook is configured.
    """
    if not webhook_url:
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    payload = {
        "username": "Infrastructure Monitor",
        "embeds": [
            {
                "title": "CRITICAL ALERT — Service Down",
                "color": 15158332,
                "fields": [
                    {"name": "Service",   "value": target_name, "inline": True},
                    {"name": "Reason",    "value": reason,      "inline": True},
                    {"name": "Timestamp", "value": timestamp,   "inline": False},
                ],
                "footer": {"text": "Infrastructure Health Monitor | Auto-generated"},
            }
        ],
    }

    try:
        resp = requests.post(webhook_url, json=payload, timeout=5)
        if resp.status_code in (200, 204):
            print(f"{Fore.MAGENTA}  Discord alert sent: {target_name}{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}  Discord alert failed (HTTP {resp.status_code}){Style.RESET_ALL}")
    except requests.exceptions.RequestException as e:
        print(f"{Fore.YELLOW}  Discord alert error: {e}{Style.RESET_ALL}")


# ── HELPERS ────────────────────────────────────────────────────
def log_event(log_file: str, message: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


def latency_label(ms: float, warn: int, crit: int) -> tuple:
    if ms < warn:
        return f"{Fore.GREEN}{ms:.0f} ms{Style.RESET_ALL}", "FAST"
    elif ms < crit:
        return f"{Fore.YELLOW}{ms:.0f} ms{Style.RESET_ALL}", "SLOW"
    else:
        return f"{Fore.RED}{ms:.0f} ms{Style.RESET_ALL}", "CRITICAL-LATENCY"


# ── CORE MONITOR ───────────────────────────────────────────────
def check_targets(config: dict) -> None:
    settings     = config["settings"]
    targets      = config["targets"]
    log_file     = settings["log_file"]
    timeout_sec  = settings["timeout_sec"]
    lat_warn     = settings["latency_warn_ms"]
    lat_crit     = settings["latency_crit_ms"]
    webhook_url  = settings.get("discord_webhook_url", "")

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n{Fore.CYAN}╔══════════════════════════════════════════════════╗")
    print(f"║   INFRASTRUCTURE HEALTH MONITOR                  ║")
    print(f"║   Run time : {now}          ║")
    print(f"║   Targets  : {len(targets):<3} (from config.json)            ║")
    print(f"╚══════════════════════════════════════════════════╝{Style.RESET_ALL}\n")

    results = []

    for target in targets:
        name   = target["name"]
        url    = target["url"]
        status = "UNKNOWN"
        msg    = ""

        try:
            start    = time.perf_counter()
            response = requests.get(url, timeout=timeout_sec, allow_redirects=True)
            elapsed  = (time.perf_counter() - start) * 1000

            lat_display, lat_text = latency_label(elapsed, lat_warn, lat_crit)

            if response.status_code == 200:
                status = "ONLINE"
                msg    = f"[ONLINE]  {name:<20} | HTTP {response.status_code} | Latency: {elapsed:.0f} ms | {lat_text}"
                print(f"{Fore.GREEN}  ONLINE   {Style.RESET_ALL}{name:<20} | HTTP {response.status_code} | Latency: {lat_display}")
            else:
                status = "WARNING"
                msg    = f"[WARNING] {name:<20} | HTTP {response.status_code} | Latency: {elapsed:.0f} ms"
                print(f"{Fore.YELLOW}  WARNING  {Style.RESET_ALL}{name:<20} | HTTP {response.status_code} | Latency: {lat_display}")

        except requests.exceptions.ConnectionError:
            status = "DOWN"
            reason = "Connection refused or host not found"
            msg    = f"[CRITICAL] {name:<20} | UNREACHABLE — {reason}"
            print(f"{Fore.RED}  CRITICAL {Style.RESET_ALL}{name:<20} | UNREACHABLE")
            send_discord_alert(webhook_url, name, reason)

        except requests.exceptions.Timeout:
            status = "TIMEOUT"
            reason = f"No response within {timeout_sec}s"
            msg    = f"[CRITICAL] {name:<20} | TIMEOUT — {reason}"
            print(f"{Fore.RED}  TIMEOUT  {Style.RESET_ALL}{name:<20} | {reason}")
            send_discord_alert(webhook_url, name, reason)

        except requests.exceptions.RequestException as e:
            status = "ERROR"
            msg    = f"[ERROR]   {name:<20} | {str(e)}"
            print(f"{Fore.YELLOW}  ERROR    {Style.RESET_ALL}{name:<20} | {str(e)}")

        log_event(log_file, msg)
        results.append({"name": name, "status": status})

    # ── SUMMARY ────────────────────────────────────────────────
    total    = len(results)
    online   = sum(1 for r in results if r["status"] == "ONLINE")
    critical = sum(1 for r in results if r["status"] in ("DOWN", "TIMEOUT"))

    print(f"\n{Fore.CYAN}  ── SUMMARY ──────────────────────────────────────────{Style.RESET_ALL}")
    print(f"  Total checked : {total}")
    print(f"  {Fore.GREEN}Online        : {online}{Style.RESET_ALL}")
    print(f"  {Fore.RED}Critical/Down : {critical}{Style.RESET_ALL}")
    print(f"\n  {Fore.BLUE}Audit log saved to: {log_file}{Style.RESET_ALL}\n")

    summary = (
        f"[SUMMARY] {critical}/{total} targets DOWN — investigation required."
        if critical > 0
        else f"[SUMMARY] All {total} targets operational."
    )
    log_event(log_file, summary)


# ── ENTRY POINT ────────────────────────────────────────────────
if __name__ == "__main__":
    cfg = load_config()
    check_targets(cfg)

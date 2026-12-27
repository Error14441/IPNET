#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IPNET single-file Android companion for Pydroid 3.
Standard library only. Provides configuration inspection and diagnostics.
It does not implement VPN, WireGuard, VMess, proxy tunnelling, or bypasses.
"""
import base64
import json
import os
import socket
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime
from urllib.parse import urlparse

REPO = "Error14441/IPNET"
BASE = "https://raw.githubusercontent.com/" + REPO + "/main/"
TIMEOUT = 12


def fetch(path):
    req = urllib.request.Request(BASE + path, headers={
        "User-Agent": "IPNET-Pydroid3/1.0"
    })
    with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
        return res.read().decode("utf-8", "replace").strip()


def get_host(value):
    value = (value or "").strip()
    if "://" in value:
        return (urlparse(value).hostname or "").lower()
    value = value.split("/", 1)[0].strip().strip("[]")
    if value.count(":") == 1:
        value = value.rsplit(":", 1)[0]
    return value.lower()


def parse_subscription(raw):
    line = next((x.strip() for x in raw.splitlines()
                 if x.strip().startswith("vmess://")), None)
    if not line:
        raise ValueError("No VMess subscription entry found")
    token = line[8:]
    token += "=" * (-len(token) % 4)
    data = base64.urlsafe_b64decode(token.encode("ascii"))
    obj = json.loads(data.decode("utf-8"))
    required = ("add", "port", "id", "net", "path", "tls")
    missing = [k for k in required if not obj.get(k)]
    if missing:
        raise ValueError("Missing fields: " + ", ".join(missing))
    return obj


def inspect_engine(raw):
    obj = json.loads(raw)
    inbounds = obj.get("inbounds")
    outbounds = obj.get("outbounds")
    if not isinstance(inbounds, list) or not isinstance(outbounds, list):
        raise ValueError("inbounds/outbounds must be JSON arrays")
    return obj


def dns_tls(host):
    if not host:
        raise ValueError("Hostname is empty")
    infos = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    ips = sorted(set(x[4][0] for x in infos))
    context = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=TIMEOUT) as raw:
        with context.wrap_socket(raw, server_hostname=host) as conn:
            version = conn.version()
    return ips, version


def line():
    print("-" * 54)


def show_config():
    print("\nDownloading public engine configuration...")
    raw = fetch("matryoshka_dvigatel.json")
    obj = inspect_engine(raw)
    print(json.dumps(obj, indent=2, ensure_ascii=False))
    print("\n[OK] JSON syntax and basic structure are valid.")


def run_diagnostics():
    report = []
    print("\nIPNET diagnostics")
    line()
    try:
        raw = fetch("matryoshka_dvigatel.json")
        engine = inspect_engine(raw)
        report.append("[OK] Engine JSON valid")
        print(report[-1])
    except Exception as exc:
        report.append("[FAIL] Engine config: " + str(exc))
        print(report[-1])
        engine = None

    try:
        raw = fetch("volchiy_sled.txt")
        vmess = parse_subscription(raw)
        host = get_host(str(vmess["add"]))
        report.append("[OK] Subscription structure valid")
        print(report[-1])
        print("[INFO] Host:", host)
        print("[INFO] Transport:", vmess.get("net"))
        print("[INFO] TLS:", vmess.get("tls"))
    except Exception as exc:
        report.append("[FAIL] Subscription: " + str(exc))
        print(report[-1])
        host = ""

    if host:
        try:
            ips, tls_version = dns_tls(host)
            report.append("[OK] DNS: " + ", ".join(ips[:5]))
            report.append("[OK] TLS handshake: " + str(tls_version))
        except Exception as exc:
            report.append("[FAIL] DNS/TLS: " + str(exc))
    else:
        report.append("[SKIP] DNS/TLS: no valid hostname")

    line()
    for item in report:
        print(item)
    save = input("\nSave this report? [y/N]: ").strip().lower()
    if save == "y":
        name = "ipnet_report_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".txt"
        with open(name, "w", encoding="utf-8") as f:
            f.write("IPNET Pydroid 3 diagnostics\n" + "\n".join(report) + "\n")
        print("[OK] Saved:", os.path.abspath(name))


def show_info():
    print("""
IPNET — Pydroid 3 single-file companion

Available:
 • Download and validate the public engine JSON
 • Decode and inspect the published subscription structure
 • Check DNS resolution and TLS reachability
 • Save a plain-text diagnostics report

Not available inside this script:
 • WireGuard VPN interface / Android VPNService
 • sing-box VMess server or client engine
 • Cloudflare tunnel provisioning
 • Windows Tkinter application
 • GitHub Actions runner/server lifecycle

Pydroid 3 runs Python code; it does not provide the native VPN
engine or Android VPNService by itself.
""")


def menu():
    while True:
        print("\n" + "=" * 54)
        print("             IPNET | PYDROID 3")
        print("=" * 54)
        print("1) Run diagnostics")
        print("2) View engine configuration")
        print("3) About / compatibility")
        print("0) Exit")
        choice = input("\nChoose: ").strip()
        try:
            if choice == "1":
                run_diagnostics()
            elif choice == "2":
                show_config()
            elif choice == "3":
                show_info()
            elif choice == "0":
                print("Bye.")
                return
            else:
                print("Invalid choice.")
        except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError) as exc:
            print("[ERROR]", exc)
        except KeyboardInterrupt:
            print("\nInterrupted.")
            return


if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\nStopped.")

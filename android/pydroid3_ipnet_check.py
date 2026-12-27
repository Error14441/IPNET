#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IPNET Android / Pydroid 3 compatibility checker.
Uses only Python standard-library modules. It diagnoses the public
repository metadata; it does NOT create a VPN, proxy tunnel, or alter
Android network settings.
"""
import argparse
import base64
import json
import socket
import ssl
import sys
import urllib.error
import urllib.request
from urllib.parse import urlparse

DEFAULT_REPO = "Error14441/IPNET"
RAW_BASE = "https://raw.githubusercontent.com"
TIMEOUT = 12


def fetch_text(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "IPNET-Pydroid-Checker/1.0",
                 "Cache-Control": "no-cache"},
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, "replace")


def check_repo_file(repo, path):
    url = "{}/{}/main/{}".format(RAW_BASE, repo, path)
    try:
        data = fetch_text(url).strip()
        if not data:
            raise ValueError("file is empty")
        print("[OK] {} downloaded ({} chars)".format(path, len(data)))
        return data
    except (OSError, ValueError, urllib.error.URLError) as exc:
        print("[FAIL] {}: {}".format(path, exc))
        return ""


def parse_host(endpoint):
    endpoint = (endpoint or "").strip()
    if not endpoint:
        return ""
    if "://" in endpoint:
        endpoint = urlparse(endpoint).hostname or ""
    endpoint = endpoint.split("/", 1)[0].strip().strip("[]")
    if ":" in endpoint and endpoint.count(":") == 1:
        endpoint = endpoint.rsplit(":", 1)[0]
    return endpoint.lower()


def check_dns_tls(host):
    if not host:
        print("[FAIL] No endpoint hostname found")
        return False
    try:
        addresses = sorted(set(item[4][0] for item in
                               socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)))
        print("[OK] DNS {} -> {}".format(host, ", ".join(addresses[:4])))
    except OSError as exc:
        print("[FAIL] DNS lookup: {}".format(exc))
        return False

    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=TIMEOUT) as raw:
            with context.wrap_socket(raw, server_hostname=host) as tls:
                print("[OK] TLS handshake: {}".format(tls.version()))
        return True
    except (OSError, ssl.SSLError) as exc:
        print("[FAIL] TLS connection: {}".format(exc))
        return False


def inspect_vmess_line(text):
    line = next((x.strip() for x in text.splitlines()
                 if x.strip().startswith("vmess://")), "")
    if not line:
        print("[FAIL] No vmess:// subscription entry found")
        return False
    try:
        payload = line[len("vmess://"):]
        payload += "=" * (-len(payload) % 4)
        config = json.loads(base64.urlsafe_b64decode(payload.encode("ascii")).decode("utf-8"))
        required = ("add", "port", "id", "net", "path", "tls")
        missing = [key for key in required if not config.get(key)]
        if missing:
            print("[FAIL] VMess entry is missing: {}".format(", ".join(missing)))
            return False
        host = parse_host(str(config.get("add", "")))
        if not host:
            print("[FAIL] VMess server address is invalid")
            return False
        print("[OK] VMess subscription structure is readable")
        print("[INFO] Server host: {}".format(host))
        print("[INFO] Transport: {}, TLS: {}".format(config.get("net"), config.get("tls")))
        return True, host
    except (ValueError, UnicodeError, json.JSONDecodeError, TypeError) as exc:
        print("[FAIL] Could not parse VMess subscription: {}".format(exc))
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Check IPNET public files and endpoint reachability on Pydroid 3."
    )
    parser.add_argument("--repo", default=DEFAULT_REPO,
                        help="GitHub repository in owner/name form")
    args = parser.parse_args()
    repo = args.repo.strip().strip("/")
    if repo.count("/") != 1 or any(part in repo for part in ("..", " ")):
        parser.error("repo must be owner/name")

    print("IPNET Pydroid 3 checker")
    print("Repository: {}".format(repo))
    print("-" * 42)

    endpoint_text = check_repo_file(repo, "medvezhiy_sled.txt")
    subscription_text = check_repo_file(repo, "volchiy_sled.txt")
    engine_text = check_repo_file(repo, "matryoshka_dvigatel.json")

    engine_ok = False
    try:
        engine = json.loads(engine_text)
        inbounds = engine.get("inbounds", [])
        engine_ok = bool(inbounds and inbounds[0].get("type") == "vmess")
        if engine_ok:
            print("[OK] Engine JSON is valid and contains a VMess inbound")
        else:
            print("[WARN] Engine JSON is valid, but expected inbound was not found")
    except (ValueError, TypeError) as exc:
        print("[FAIL] Engine JSON: {}".format(exc))

    vmess_result = inspect_vmess_line(subscription_text)
    if isinstance(vmess_result, tuple):
        _, vmess_host = vmess_result
    else:
        vmess_host = parse_host(endpoint_text)

    endpoint_ok = check_dns_tls(vmess_host)
    print("-" * 42)
    if engine_ok and vmess_result and endpoint_ok:
        print("Diagnostic result: repository files and endpoint look reachable.")
    else:
        print("Diagnostic result: one or more checks failed; see messages above.")
    print("Note: this checker does not start a VPN or proxy connection.")
    return 0 if engine_ok and vmess_result and endpoint_ok else 1


if __name__ == "__main__":
    sys.exit(main())

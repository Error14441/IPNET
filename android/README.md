# IPNET Android / Pydroid 3

This folder contains a Python 3 diagnostic utility for Android.

## Run in Pydroid 3

1. Open Pydroid 3 and create/open a Python file.
2. Download `pydroid3_ipnet_check.py` from this folder in the repository.
3. Run it. No pip packages are required.
4. To inspect a different public repository, run:

```bash
python pydroid3_ipnet_check.py --repo OWNER/REPOSITORY
```

The checker verifies that the public engine JSON is valid, reads the published
VMess subscription structure, and checks DNS/TLS reachability of the published
hostname. It does not start a VPN or proxy, install a native networking core,
or modify Android network settings.

## Important Android limitation

Pydroid 3 runs Python code but does not itself provide Android's VPNService
or implement the VMess/WebSocket VPN engine. A full device-wide VPN requires
a compatible Android VPN client/native core and Android's user-approved VPN
permission flow. This Python file is a diagnostic companion, not a replacement
for that client.

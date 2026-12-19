# Proton VPN Free in IPNET

## Purpose

Proton VPN Free is an optional, user-operated VPN client that can be used separately from IPNET. IPNET does not automate Proton's app, manage a Proton account, or control server selection.

Official download: https://protonvpn.com/download

## User setup

1. Install Proton VPN from Proton's official download page or the official app store for your platform.
2. Sign in or create an account and select the Free plan.
3. In the app, choose **United States** if Proton currently offers it to Free users. Proton controls free-server availability and selection; the exact interface and available locations can change.
4. Connect in the Proton app.
5. While connected, visit https://ipinfo.io/ to view the public IP, country, and ASN shown to websites.

No credentials, account tokens, browsing history, or full-screen screenshots should be sent to IPNET maintainers. An IP address is sensitive personal network information; share it only privately when analysis is necessary.

## What this does not guarantee

- Proton VPN Free does not guarantee a residential or home-ISP exit address.
- An exit address may be classified by third-party services as VPN, proxy, hosting, or data-center infrastructure.
- A US geolocation result does not prove that an address belongs to a residential ISP.
- IPNET does not attempt to disguise VPN use, bypass access controls, or defeat fraud-prevention systems. Respect each site's terms and access policies.

## GitHub Actions boundary

The `protonvpn-free-preflight.yml` workflow checks whether a GitHub-hosted runner can resolve and reach Proton's public website over DNS, TLS, and HTTPS. IPv4 and IPv6 reachability are reported independently.

**These checks do not run Proton VPN.** Their network observations belong to the GitHub runner, not the user's device and not a Proton VPN exit. They cannot validate the user's tunnel, exit country, DNS leak status, IPv6 leak status, speed, or stability.

A real tunnel observation is only available when the user independently connects the official Proton app and checks the public IP from that same device and connection.

## IP report format

For any manually supplied observation, use `schemas/ip-report.schema.json`. Set `measurement_context` to `user_reported_vpn_session` only when the IP was observed while the user confirms Proton VPN was connected. Set it to `github_runner` for CI observations. Do not mix these contexts or describe a runner IP as a Proton exit IP.

Reports should contain only the minimum necessary network metadata. Do not add account identifiers, device identifiers, credentials, or browsing data.


## Optional real Proton tunnel in GitHub Actions

The `proton-wireguard-exit.yml` workflow can route its own GitHub Actions job through a Proton WireGuard tunnel. This is a real tunnel test, unlike the public-website preflight workflow. It does not route your phone or any other IPNET deployment through Proton.

### One-time maintainer setup

1. Sign in to your Proton account and open **Downloads → WireGuard configuration**.
2. Generate a configuration using the Free-plan options and select a US server only if Proton makes one available to your Free account. Proton's configuration page documents WireGuard config generation; server availability and plan restrictions are controlled by Proton.
3. In the IPNET GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Create a secret named `PROTON_WG_CONFIG` and paste the complete downloaded `.conf` file as its value. Never commit this file or print it in logs: it contains a private key.
5. Open **Actions → Proton VPN WireGuard exit (Free plan) → Run workflow**.

The workflow installs WireGuard on the GitHub-hosted runner, brings up the supplied tunnel, checks the observed public IP metadata, and fails if the observed country is not US. It removes the tunnel and temporary configuration at job exit. The report artifact is retained for one day.

**Important:** This requires a valid Proton-generated WireGuard configuration that your Free account is permitted to create/use. The workflow cannot sign in to Proton, generate the config, or access your account automatically. If Proton does not offer a US config to the Free plan, this method cannot create one by itself. A successful run proves only that this GitHub runner used that Proton tunnel; it does not route the user's phone or other IPNET environments through Proton. Do not use this workflow to evade a website's access or fraud controls.

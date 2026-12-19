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

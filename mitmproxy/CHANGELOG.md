# Changelog

## 12.3.2

- Update to `mitmproxy/mitmproxy:12.3.2`.
- Upstream changes: https://github.com/mitmproxy/mitmproxy/blob/main/CHANGELOG.md

## 12.3.1.1

- Default host ports are now 8888 (proxy) and 8889 (web interface), because 8080 is often used by other apps. Existing installs keep their port settings.
- The startup message names the host ports instead of the container ports.

## 12.3.1

- First release: Home Assistant app for `mitmproxy/mitmproxy:12.3.1` (mitmweb).
- HTTP(S) proxy on port 8080, web interface on port 8081 with a required password, WireGuard mode on 51820/udp.
- The CA certificate and WireGuard keys are kept in the app's data, so devices keep trusting the proxy across restarts and updates.
- WireGuard client config with the Home Assistant host's LAN address, as a file and a QR code in `/share/mitmproxy` and in the log.
- Readable flow log: every request/response as one JSON line in `/share/mitmproxy/flows/<date>/<hour>.jsonl`, with secrets masked by default and a note for clients that reject the certificate (certificate pinning).
- Optional `.mitm` capture files, pass-through hosts, proxy login and automatic cleanup after a retention period.

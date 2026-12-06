"""Home Assistant wrapper for mitmweb.

Reads /data/options.json, prepares the persistent config dir and the
WireGuard client config, then replaces itself with mitmweb.
"""

import io
import json
import os
import sys
import urllib.request
from pathlib import Path

OPTIONS_FILE = Path("/data/options.json")
CONFDIR = Path("/data/mitmproxy")
SHARE_DIR = Path("/share/mitmproxy")
PROXY_PORT = 8080
WEB_PORT = 8081
WIREGUARD_PORT = 51820


def log(msg: str) -> None:
    print(f"[mitmproxy-app] {msg}", flush=True)


def fail(msg: str) -> None:
    log(f"ERROR: {msg}")
    sys.exit(1)


def host_ip() -> str | None:
    """Primary LAN IPv4 address of the Home Assistant host, via the Supervisor."""
    token = os.environ.get("SUPERVISOR_TOKEN")
    if not token:
        return None
    req = urllib.request.Request(
        "http://supervisor/network/info",
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.load(resp)["data"]
    except Exception as e:  # noqa: BLE001
        log(f"Could not read the host network info: {e}")
        return None
    interfaces = data.get("interfaces", [])
    interfaces.sort(key=lambda i: not i.get("primary", False))
    for iface in interfaces:
        for addr in (iface.get("ipv4") or {}).get("address") or []:
            return addr.split("/")[0]
    return None


def write_wireguard_client_conf(endpoint_host: str) -> None:
    import mitmproxy_rs

    conf_path = CONFDIR / "wireguard.conf"
    if not conf_path.exists():
        conf_path.write_text(
            json.dumps(
                {
                    "server_key": mitmproxy_rs.wireguard.genkey(),
                    "client_key": mitmproxy_rs.wireguard.genkey(),
                },
                indent=4,
            )
        )
        conf_path.chmod(0o600)
    keys = json.loads(conf_path.read_text())
    client_conf = (
        "[Interface]\n"
        f"PrivateKey = {keys['client_key']}\n"
        "Address = 10.0.0.1/32\n"
        "DNS = 10.0.0.53\n"
        "\n"
        "[Peer]\n"
        f"PublicKey = {mitmproxy_rs.wireguard.pubkey(keys['server_key'])}\n"
        "AllowedIPs = 0.0.0.0/0\n"
        f"Endpoint = {endpoint_host}:{WIREGUARD_PORT}\n"
    )
    out = SHARE_DIR / "wireguard-client.conf"
    out.write_text(client_conf)
    out.chmod(0o600)

    try:
        import qrcode
        import qrcode.image.svg

        qr = qrcode.QRCode(border=2)
        qr.add_data(client_conf)
        qr.make(fit=True)
        qr.make_image(image_factory=qrcode.image.svg.SvgPathFillImage).save(
            str(SHARE_DIR / "wireguard-client-qr.svg")
        )
        ascii_qr = io.StringIO()
        qr.print_ascii(out=ascii_qr, invert=True)
        log("WireGuard client QR code (scan it with the WireGuard app):\n" + ascii_qr.getvalue())
    except Exception as e:  # noqa: BLE001
        log(f"Could not draw the WireGuard QR code: {e}")
    log(
        f"WireGuard client config written to {out} (endpoint {endpoint_host}:{WIREGUARD_PORT})."
    )


def main() -> None:
    opts = json.loads(OPTIONS_FILE.read_text())

    web_password = (opts.get("web_password") or "").strip()
    if len(web_password) < 8:
        fail(
            "Set a web password of at least 8 characters in the app configuration. "
            "It protects the web interface, which shows all captured traffic."
        )

    CONFDIR.mkdir(parents=True, exist_ok=True)
    SHARE_DIR.mkdir(parents=True, exist_ok=True)

    args = [
        "mitmweb",
        "--set", f"confdir={CONFDIR}",
        "--set", "web_host=0.0.0.0",
        "--set", f"web_port={WEB_PORT}",
        "--set", "web_open_browser=false",
        "--set", f"web_password={web_password}",
        "--mode", f"regular@{PROXY_PORT}",
        "--set", f"anticache={'true' if opts.get('anticache', True) else 'false'}",
    ]

    proxy_auth = (opts.get("proxy_auth") or "").strip()
    if proxy_auth:
        if ":" not in proxy_auth:
            fail('Proxy authentication must look like "username:password".')
        args += ["--set", f"proxyauth={proxy_auth}"]

    if opts.get("wireguard", True):
        args += ["--mode", f"wireguard@{WIREGUARD_PORT}"]
        endpoint = host_ip()
        if endpoint:
            write_wireguard_client_conf(endpoint)
        else:
            log(
                "Could not find the host's LAN address; edit the Endpoint in the "
                "WireGuard config shown in the web interface to your Home Assistant IP."
            )

    for pattern in opts.get("ignore_hosts") or []:
        pattern = pattern.strip()
        if pattern:
            args += ["--ignore-hosts", pattern]

    retention = int(opts.get("retention_days", 7))
    args += [
        "-s", "/ha/flowlog.py",
        "--set", f"flowlog_enabled={'true' if opts.get('flow_log', True) else 'false'}",
        "--set", f"flowlog_dir={SHARE_DIR / 'flows'}",
        "--set", f"flowlog_body_kb={int(opts.get('flow_log_body_kb', 32))}",
        "--set", f"flowlog_redact={'true' if opts.get('redact_secrets', True) else 'false'}",
        "--set", f"flowlog_retention_days={retention}",
        "--set", f"flowlog_cleanup_dirs={SHARE_DIR / 'flows'},{SHARE_DIR / 'mitm'}",
    ]
    if opts.get("save_mitm_files", False):
        args += ["--set", f"save_stream_file=+{SHARE_DIR / 'mitm'}/%Y-%m-%d.mitm"]

    log(
        f"Proxy on port {PROXY_PORT}, web interface on port {WEB_PORT}"
        + (f", WireGuard on {WIREGUARD_PORT}/udp" if opts.get("wireguard", True) else "")
        + "."
    )
    os.execvp(args[0], args)


if __name__ == "__main__":
    main()

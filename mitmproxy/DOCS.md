# mitmproxy

Runs [mitmproxy](https://mitmproxy.org/) (the `mitmweb` interface) as a Home
Assistant app, so you can see what your phone or another device sends and
receives over HTTP and HTTPS - for example to find out how a vendor app talks
to its cloud before integrating the device into Home Assistant.

This app is a thin wrapper around the official image `mitmproxy/mitmproxy`;
all functionality comes from mitmproxy itself. On top of it the app adds:

- a persistent CA certificate (devices keep trusting it across restarts),
- a ready-made WireGuard client config with your Home Assistant's address,
- a **readable flow log** in `/share/mitmproxy/flows` - plain JSON lines that
  you, a script or an AI assistant can read without mitmproxy.

## First start

1. Set a **Web password** (at least 8 characters) in the Configuration tab and
   start the app.
2. Open `http://<home-assistant-ip>:8889` and log in with the password.

## Connecting an iPhone

You can use either the Wi-Fi proxy or WireGuard. Both need the mitmproxy
certificate installed and trusted once.

### Option A: Wi-Fi proxy (only at home)

1. **Settings → Wi-Fi → (i) next to your network → Configure Proxy → Manual**
   - Server: your Home Assistant IP, Port: `8888`
   - Authentication: only if you set **Proxy login**.
2. Turn the proxy off again the same way when you are done.

### Option B: WireGuard (one switch, also works on mobile data via your VPN)

1. Install the **WireGuard** app from the App Store.
2. **+ → Create from QR code** and scan the QR code from the app's **Log**
   tab, or import `/share/mitmproxy/wireguard-client.conf`
   (`wireguard-client-qr.svg` next to it is the same QR code as an image).
3. Turn the tunnel on to capture, off to stop.

The config points to your Home Assistant's LAN address. To use it away from
home, forward UDP 51820 to Home Assistant on your router (or reach your LAN
through another VPN first) and change the Endpoint in the WireGuard app.

### Installing the certificate

1. With the proxy or the tunnel on, open **http://mitm.it** in **Safari** and
   download the iOS profile.
2. **Settings → General → VPN & Device Management** → install the
   *mitmproxy* profile.
3. **Settings → General → About → Certificate Trust Settings** → turn on full
   trust for *mitmproxy*.

The certificate stays valid as long as the app's data is kept, so you only do
this once. If you uninstall the app, also remove the profile from the phone.

## Reading captures

- **Web interface** (port 8889): live view, filters, request details.
- **Flow log**: `/share/mitmproxy/flows/<YYYY-MM-DD>/<HH>.jsonl`, one JSON
  object per request with method, URL, headers, status and bodies (text
  bodies as text, binary ones as base64, cut at *Body size in the flow log*).
  Authorization headers and cookies are masked unless you turn off
  **Mask secrets in the flow log**.
- **.mitm files** (optional): `/share/mitmproxy/mitm/<date>.mitm`, the full
  capture in mitmproxy's own format.

Files older than **Keep captures (days)** are deleted automatically.

## Apps that refuse the proxy (certificate pinning)

Some apps (banking, many Apple services, some vendor apps) only accept their
own certificates. Their connections fail while the proxy is on, and the flow
log gets a `"event": "tls_failed_client"` line with the host name. Add such
hosts to **Pass-through hosts** (regular expressions, e.g.
`^(.+\.)?apple\.com:443$`) so they keep working without being decrypted.
mitmproxy cannot show the content of these connections.

## Security

- Anyone who can use the proxy can route traffic through Home Assistant; set a
  **Proxy login** if your LAN has devices you do not trust.
- The web interface and the files in `/share/mitmproxy` contain everything the
  device sent, including logins. Keep the web password private and turn the
  proxy off on the device when you are not capturing.
- Do not expose the proxy and web ports to the internet.

The default host ports are 8888 (proxy) and 8889 (web interface), because
8080 is often taken by other apps. You can change them in the **Network**
section of the app.

## Support

If this Home Assistant packaging is useful to you, you can support my work:

[![GitHub Sponsors](https://img.shields.io/badge/GitHub%20Sponsors-sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/adkulik)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/adkulik)

mitmproxy itself is developed by the [mitmproxy project](https://github.com/mitmproxy/mitmproxy)
(MIT license); please consider supporting it too.

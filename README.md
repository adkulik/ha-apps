# adkulik Home Assistant apps

Home Assistant app (add-on) repository.

[![Add repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fadkulik%2Fha-apps)

## Apps

| App | Description |
|-----|-------------|
| [UniFi Network MCP](unifi_network_mcp/DOCS.md) | MCP server for the UniFi Network application (wrapper around [sirkirby/unifi-mcp](https://github.com/sirkirby/unifi-mcp)), read-only by default |
| [mitmproxy](mitmproxy/DOCS.md) | HTTPS proxy ([mitmproxy](https://mitmproxy.org/)) for inspecting the traffic of your phone or other devices, with a WireGuard mode and readable traffic logs in `/share` |

## Installation

In Home Assistant go to **Settings → Apps → App store → ⋮ → Repositories** and add:

```
https://github.com/adkulik/ha-apps
```

## Support

If this Home Assistant packaging is useful to you, you can support my work:

[![GitHub Sponsors](https://img.shields.io/badge/GitHub%20Sponsors-sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/adkulik)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/adkulik)

The UniFi Network MCP server itself is the work of
[sirkirby](https://github.com/sirkirby/unifi-mcp), and mitmproxy is developed by
the [mitmproxy project](https://github.com/mitmproxy/mitmproxy); please consider
supporting the upstream projects too.

## Credits

The UniFi Network MCP server is developed by [sirkirby](https://github.com/sirkirby/unifi-mcp)
(MIT license), mitmproxy by the [mitmproxy project](https://github.com/mitmproxy/mitmproxy)
(MIT license). This repository only contains the Home Assistant packaging.

# adkulik Home Assistant apps

A Home Assistant app (add-on) repository. Each folder is one app that wraps an upstream project in a container:

- `unifi_network_mcp/`: an MCP server for the UniFi Network application, a wrapper around sirkirby/unifi-mcp. Read-only by default.
- `mitmproxy/`: an HTTPS proxy for inspecting the traffic of the user's own devices, with a WireGuard mode and traffic logs in `/share`.

This repository holds only the packaging. Bugs in the wrapped software belong upstream.

## Layout of an app

- `config.yaml`: name, version, ports, options and their schema. `build.yaml`: base images. `Dockerfile`: the image.
- `run.py`: reads the options and starts the upstream program. `flowlog.py` (mitmproxy): writes the readable traffic log.
- `DOCS.md`: what the user reads in Home Assistant. `CHANGELOG.md`: one section per version. `translations/en.yaml`: labels of the options.
- `.github/workflows/update-*.yml`: check daily for a new upstream release and bump the app.

## Rules for changes

- The app version is the upstream version, optionally with a fourth number for a wrapper-only release (`0.50.3.1`). Do not use a `-1` suffix: Home Assistant treats it as a pre-release. The update workflows parse `version: "..."` in `config.yaml`, so keep that line in this exact form.
- A new or changed option needs its schema in `config.yaml`, a label in `translations/en.yaml`, a paragraph in `DOCS.md` and a line in `CHANGELOG.md`.
- Both apps handle sensitive things: UniFi credentials, and other devices' decrypted traffic. Passwords and tokens must not reach the app log. Keep the safe defaults: the UniFi server asks before it changes anything (`permission_mode: confirm`), mitmproxy needs a web password of at least 8 characters, and nothing is exposed beyond the listed ports.
- Ask for the fewest permissions that work in `config.yaml` (`hassio_api`, `host_network`, `privileged`, `map`). A pull request that adds one must say why.
- Upstream images in `build.yaml` and packages in the `Dockerfile` are pinned to a version, never `latest`.

## When you review a pull request

- Look for real defects first: an app that will not start, options that are read but not in the schema, secrets in logs, wider permissions or ports than before.
- In workflow files, check that nothing from outside (upstream version strings, API answers) reaches a shell command unchecked.
- Say what breaks and for whom. Skip style remarks.

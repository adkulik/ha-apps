"""mitmproxy addon: write every finished flow as one JSON line.

Files go to <flowlog_dir>/<YYYY-MM-DD>/<HH>.jsonl, so a capture can be read
as plain text (e.g. by an assistant through Home Assistant's file access)
without mitmproxy itself. Old files are removed after the retention period.
"""

from __future__ import annotations

import base64
import json
import logging
import shutil
import time
from datetime import datetime, timedelta
from pathlib import Path

from mitmproxy import ctx, http

logger = logging.getLogger(__name__)

SECRET_HEADERS = {
    "authorization",
    "proxy-authorization",
    "cookie",
    "set-cookie",
    "x-api-key",
    "x-auth-token",
    "x-csrf-token",
    "x-xsrf-token",
}
TEXT_TYPES = (
    "text/",
    "application/json",
    "application/xml",
    "application/javascript",
    "application/x-www-form-urlencoded",
    "application/graphql",
    "+json",
    "+xml",
)


def _mask(value: str) -> str:
    if len(value) <= 8:
        return "<redacted>"
    return f"<redacted {len(value)} chars, ends …{value[-4:]}>"


class FlowLog:
    def __init__(self) -> None:
        self._last_cleanup = 0.0

    def load(self, loader) -> None:
        loader.add_option("flowlog_enabled", bool, True, "Write flows as JSON lines.")
        loader.add_option("flowlog_dir", str, "/share/mitmproxy/flows", "Directory for the JSON-lines files.")
        loader.add_option("flowlog_body_kb", int, 32, "Max body size kept per message, in KB (0 = no bodies).")
        loader.add_option("flowlog_redact", bool, True, "Mask auth headers and cookies.")
        loader.add_option("flowlog_retention_days", int, 7, "Delete capture files older than this.")
        loader.add_option("flowlog_cleanup_dirs", str, "", "Comma-separated directories to clean up.")

    def running(self) -> None:
        self._cleanup()

    # --- helpers -----------------------------------------------------------

    def _headers(self, headers) -> dict[str, str | list[str]]:
        out: dict[str, str | list[str]] = {}
        for name, value in headers.items(multi=True):
            if ctx.options.flowlog_redact and name.lower() in SECRET_HEADERS:
                value = _mask(value)
            if name in out:
                prev = out[name]
                out[name] = (prev if isinstance(prev, list) else [prev]) + [value]
            else:
                out[name] = value
        return out

    def _body(self, message: http.Message) -> dict | None:
        limit = ctx.options.flowlog_body_kb * 1024
        try:
            raw = message.get_content(strict=False) or b""
        except Exception:  # noqa: BLE001
            raw = message.raw_content or b""
        if not raw:
            return None
        info: dict = {"size": len(raw)}
        if limit <= 0:
            return info
        ctype = message.headers.get("content-type", "").lower()
        chunk = raw[:limit]
        if any(t in ctype for t in TEXT_TYPES) or not ctype:
            try:
                info["text"] = chunk.decode("utf-8")
            except UnicodeDecodeError:
                if ctype:
                    info["text"] = chunk.decode("utf-8", errors="replace")
                else:
                    info["base64"] = base64.b64encode(chunk).decode()
        else:
            info["base64"] = base64.b64encode(chunk).decode()
        if len(raw) > limit:
            info["truncated"] = True
        return info

    def _write(self, record: dict) -> None:
        now = datetime.now()
        path = Path(ctx.options.flowlog_dir) / now.strftime("%Y-%m-%d") / f"{now:%H}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        if time.time() - self._last_cleanup > 3600:
            self._cleanup()

    def _cleanup(self) -> None:
        self._last_cleanup = time.time()
        cutoff = datetime.now() - timedelta(days=ctx.options.flowlog_retention_days)
        for d in filter(None, ctx.options.flowlog_cleanup_dirs.split(",")):
            base = Path(d)
            if not base.is_dir():
                continue
            for entry in base.iterdir():
                try:
                    if datetime.fromtimestamp(entry.stat().st_mtime) >= cutoff:
                        continue
                    if entry.is_dir():
                        shutil.rmtree(entry)
                    else:
                        entry.unlink()
                except OSError as e:
                    logger.warning(f"flowlog: could not remove {entry}: {e}")

    # --- events --------------------------------------------------------------

    def _record(self, flow: http.HTTPFlow) -> None:
        if not ctx.options.flowlog_enabled:
            return
        req = flow.request
        rec: dict = {
            "time": datetime.fromtimestamp(req.timestamp_start).isoformat(timespec="milliseconds"),
            "id": flow.id,
            "client": flow.client_conn.peername[0] if flow.client_conn.peername else None,
            "method": req.method,
            "url": req.pretty_url,
            "http_version": req.http_version,
            "request": {"headers": self._headers(req.headers), "body": self._body(req)},
        }
        if flow.response:
            resp = flow.response
            rec["status"] = resp.status_code
            rec["response"] = {
                "reason": resp.reason,
                "headers": self._headers(resp.headers),
                "body": self._body(resp),
            }
            if resp.timestamp_end:
                rec["duration_ms"] = round((resp.timestamp_end - req.timestamp_start) * 1000)
        if flow.error:
            rec["error"] = flow.error.msg
        if flow.websocket:
            rec["websocket_messages"] = len(flow.websocket.messages)
        self._write(rec)

    def response(self, flow: http.HTTPFlow) -> None:
        if not flow.websocket:
            self._record(flow)

    def error(self, flow: http.HTTPFlow) -> None:
        self._record(flow)

    def websocket_end(self, flow: http.HTTPFlow) -> None:
        self._record(flow)

    def tls_failed_client(self, data) -> None:
        # Typical for apps with certificate pinning: worth seeing in the log.
        if not ctx.options.flowlog_enabled:
            return
        self._write(
            {
                "time": datetime.now().isoformat(timespec="milliseconds"),
                "event": "tls_failed_client",
                "client": data.context.client.peername[0] if data.context.client.peername else None,
                "sni": data.context.client.sni,
                "error": data.conn.error,
                "hint": "The client rejected the mitmproxy certificate (certificate pinning or CA not trusted). Add the host to ignore_hosts to pass it through.",
            }
        )


addons = [FlowLog()]

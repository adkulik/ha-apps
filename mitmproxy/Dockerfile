ARG BUILD_FROM
FROM ${BUILD_FROM}

# Thin Home Assistant wrapper: translate /data/options.json into mitmweb
# options, then exec mitmweb as PID 1. flowlog.py is a mitmproxy addon that
# writes every flow as one JSON line to /share/mitmproxy/flows.
RUN pip install --no-cache-dir "qrcode==8.*"

COPY run.py flowlog.py /ha/

# The upstream entrypoint only adjusts the user of the default config dir;
# this app keeps its config (CA certificate, WireGuard keys) in /data.
ENTRYPOINT []
CMD ["python3", "/ha/run.py"]

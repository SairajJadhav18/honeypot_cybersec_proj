"""Shared logger: every honeypot writes one JSON object per line to logs/events.jsonl.

Why JSON Lines? Each line is a complete record, so the file can be appended to
safely while it is being read, and tools like `jq`, pandas or a SIEM can load it
without a custom parser.
"""
import json
import os
import threading
from datetime import datetime, timezone

LOG_PATH = os.environ.get("HONEYPOT_LOG", "logs/events.jsonl")
_lock = threading.Lock()  # several connections may log at the same moment


def log_event(service: str, src_ip: str, event: str, **fields) -> None:
    record = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "service": service,      # "ssh" or "http"
        "src_ip": src_ip,        # who connected
        "event": event,          # e.g. "connect", "login_attempt", "command"
        **fields,
    }
    os.makedirs(os.path.dirname(LOG_PATH) or ".", exist_ok=True)
    line = json.dumps(record, ensure_ascii=False)
    with _lock, open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line, flush=True)  # also show it live in `docker compose logs`

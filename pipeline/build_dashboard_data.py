"""Turn raw honeypot data into the small summary file the dashboard reads.

Inputs
  data/raw/cowrie_sample_sessions.jsonl  public dataset (see download_dataset.py)
  logs/events.jsonl                      your own honeypot's logs (optional)
  logs/cowrie/cowrie.json                Cowrie's logs, if you ran it (optional)
Output
  docs/data/summary.json                 everything the website needs, nothing more

Why a summary instead of publishing raw logs? The website loads faster, and we
decide exactly what becomes public. Raw logs can contain IP addresses and
passwords; the summary only holds counts, and anonymises anything identifying.

Lesson: lessons/04-data-pipeline.md
Usage:  python pipeline/build_dashboard_data.py
"""
import collections
import ipaddress
import json
import pathlib
from datetime import datetime

import pycountry

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/cowrie_sample_sessions.jsonl"
LOCAL_LOG = ROOT / "logs/events.jsonl"
COWRIE_LOG = ROOT / "logs/cowrie/cowrie.json"   # written by the optional Cowrie container
OUT = ROOT / "docs/data/summary.json"

# Plain-English meaning of each attack category (from the dataset's label taxonomy).
LABEL_HELP = {
    "Botnet propagation": "Tries to download and run malware that enlists the server in a botnet (Mirai-style).",
    "Persistence setup": "Plants the attacker's own SSH key or changes passwords so they can come back later.",
    "Reconnaissance": "Looks around: CPU, OS, users and running processes, to decide if the box is worth using.",
    "Credential brute force (login only)": "Guessed a password, then left. The login is sold or saved for later.",
    "Proxy / tunnel abuse": "Uses the server as a relay to hide where their traffic really comes from.",
    "Payload drop": "Uploads a file without doing anything else we could classify.",
    "Defense evasion": "Kills competing malware, clears logs or disables the firewall.",
    "Cryptomining": "Installs a cryptocurrency miner to burn the victim's CPU for profit.",
    "Unclassified": "Typed commands our rules could not place in any category.",
}

# What the most common attacker commands are actually doing.
COMMAND_HELP = [
    ("authorized_keys", "Replaces the server's SSH keys with the attacker's, a permanent backdoor."),
    ("chattr -ia .ssh", "Removes the 'immutable' flag so the SSH key folder can be overwritten."),
    ("/proc/cpuinfo", "Counts CPU cores: is this machine worth using for cryptomining?"),
    (">/var/run/.x", "Finds a folder it can write to, to drop malware into."),
    ("uname", "Asks which OS and CPU type this is, to pick the right malware build."),
    ("crontab", "Checks scheduled jobs, often to add one that restarts the malware."),
    ("free -m", "Checks how much memory the machine has."),
    ("ls -lh $(which ls)", "Checks whether common tools are real or a honeypot's fakes."),
    ("nproc", "Counts CPU cores."),
    ("which ls", "Checks whether common tools are real or a honeypot's fakes."),
    ("passwd", "Changes the account password to lock out the real owner."),
    ("lscpu", "Reads CPU details to judge the machine's value."),
    ("enable", "Router/IoT shell escape: tries to reach a privileged prompt."),
    ("system", "Router/IoT shell escape: tries to break out of a restricted menu."),
    ("linuxshell", "Router/IoT shell escape: asks the device for a Linux shell."),
    ("shell", "Asks a restricted device for a full shell."),
    ("sh", "Starts a shell, typical first step of IoT botnets."),
    ("w", "Lists who else is logged in: is anyone watching?"),
    ("top", "Looks at running processes and CPU load."),
    ("ps ", "Lists running processes, often to find and kill rival malware."),
    ("cat /etc/passwd", "Reads the list of user accounts."),
    ("ifconfig", "Reads the network setup."),
    ("history", "Reads or wipes the command history to hide tracks."),
    ("wget", "Downloads a file, usually malware."),
    ("curl", "Downloads a file, usually malware."),
    ("df -h", "Checks disk space."),
]


def explain(cmd: str) -> str:
    for needle, text in COMMAND_HELP:
        if cmd.strip() == needle or (len(needle) > 3 and needle in cmd):
            return text
    return ""


def country(alpha2: str):
    c = pycountry.countries.get(alpha_2=alpha2)
    if not c:
        return None
    return {"code": alpha2, "num": c.numeric, "name": getattr(c, "common_name", c.name)}


def top(counter: collections.Counter, n: int):
    return counter.most_common(n)


def summarise_dataset(rows):
    days = collections.Counter(r["start_time"][:10] for r in rows)
    countries = collections.Counter(r["src_country"] for r in rows if r.get("src_country"))
    labels = collections.Counter(r["label"] for r in rows)
    mitre = collections.Counter((t["id"], t["name"]) for r in rows for t in r["mitre_techniques"])
    # count each command once per session, so one chatty bot doesn't dominate
    commands = collections.Counter(c.strip() for r in rows for c in set(r["commands"]) if c.strip())
    clients = collections.Counter((r.get("client_version") or "").replace("SSH-2.0-", "")
                                  for r in rows if r.get("client_version"))
    protocols = collections.Counter(r.get("protocol") or "unknown" for r in rows)
    hosting = sum(1 for r in rows if r.get("src_is_hosting"))
    ssh_key = sum(1 for r in rows if r["features"].get("has_ssh_key"))
    downloads = sum(1 for r in rows if r["features"].get("n_downloads"))
    starts = sorted(r["start_time"] for r in rows)
    first, last = starts[0][:10], starts[-1][:10]
    span = (datetime.fromisoformat(last) - datetime.fromisoformat(first)).days + 1

    country_rows = []
    for code, n in countries.most_common():
        c = country(code)
        if c:
            country_rows.append({**c, "n": n})

    return {
        "source": {
            "name": "Cowrie SSH/Telnet Honeypot, AI-Ready Attack Sessions (free sample)",
            "author": "Elsiddik",
            "url": "https://huggingface.co/datasets/elsiddik/cowrie-honeypot-ai-sample",
            "license": "CC BY 4.0",
            "license_url": "https://creativecommons.org/licenses/by/4.0/",
            "note": "The publisher balanced this sample across attack types (about 150 sessions "
                    "per common type), so the type mix shows variety, not real-world frequency.",
        },
        "kpis": {
            "sessions": len(rows),
            "first": first, "last": last, "days": span,
            "countries": len(country_rows),
            "telnet": protocols.get("telnet", 0),
            "ssh": protocols.get("ssh", 0),
            "hosting": hosting,
            "ssh_key": ssh_key,
            "downloads": downloads,
            "commands": sum(len(r["commands"]) for r in rows),
        },
        "daily": [{"d": d, "n": n} for d, n in sorted(days.items())],
        "countries": country_rows,
        "labels": [{"name": k, "n": n, "help": LABEL_HELP.get(k, "")} for k, n in labels.most_common()],
        "mitre": [{"id": i, "name": nm, "n": n} for (i, nm), n in top(mitre, 10)],
        "commands": [{"cmd": c[:90], "n": n, "help": explain(c)} for c, n in top(commands, 12)],
        "clients": [{"name": k, "n": n} for k, n in top(clients, 8)],
    }


def mask_ip(ip: str) -> str:
    """Hide the last part of an address: 203.0.113.57 -> 203.0.113.x"""
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return "unknown"
    if addr.version == 4:
        return ".".join(ip.split(".")[:3]) + ".x"
    return ip.split(":")[0] + ":…"


def read_jsonl(path: pathlib.Path):
    if not path.exists():
        return []
    out = []
    for line in path.open(encoding="utf-8", errors="replace"):
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass  # a half-written last line while the honeypot is running
    return out


def from_cowrie(e: dict):
    """Translate one Cowrie event into the same shape our own honeypot logs.
    Normalising different sources into one schema is everyday work in a SOC."""
    kind = e.get("eventid", "")
    base = {"time": e.get("timestamp", "")[:19] + "+00:00", "service": "cowrie",
            "src_ip": e.get("src_ip", "")}
    if kind in ("cowrie.login.failed", "cowrie.login.success"):
        return {**base, "event": "login_attempt", "username": e.get("username", ""),
                "password": e.get("password", ""), "success": kind.endswith("success")}
    if kind == "cowrie.command.input":
        return {**base, "event": "command", "command": e.get("input", "")}
    if kind == "cowrie.session.connect":
        return {**base, "event": "connect"}
    return None


def summarise_local(path: pathlib.Path, cowrie_path: pathlib.Path = COWRIE_LOG):
    """Summarise your own honeypots' logs (custom + Cowrie), if you have run them."""
    events = read_jsonl(path) + [x for x in map(from_cowrie, read_jsonl(cowrie_path)) if x]
    attempts = [e for e in events if e["event"] == "login_attempt"]
    if not attempts:
        return None
    return {
        "attempts": len(attempts),
        "by_service": dict(collections.Counter(e["service"] for e in attempts)),
        "sources": len({e["src_ip"] for e in events}),
        "first": min(e["time"] for e in events), "last": max(e["time"] for e in events),
        "usernames": top(collections.Counter(e.get("username", "") for e in attempts), 8),
        "passwords": top(collections.Counter(e.get("password", "") for e in attempts if "password" in e), 8),
        "paths": top(collections.Counter(e.get("path", "") for e in events
                                         if e["service"] == "http" and e["event"] == "request"), 6),
        "commands": top(collections.Counter(e["command"] for e in events if e["event"] == "command"), 8),
        "recent": [{"time": e["time"], "service": e["service"], "src": mask_ip(e["src_ip"]),
                    "username": e.get("username", ""), "password": e.get("password", "")}
                   for e in sorted(attempts, key=lambda e: e["time"])[-12:]][::-1],
    }


if __name__ == "__main__":
    rows = [json.loads(l) for l in RAW.open(encoding="utf-8") if l.strip()]
    summary = summarise_dataset(rows)
    summary["local"] = summarise_local(LOCAL_LOG)
    summary["generated"] = datetime.now().isoformat(timespec="seconds")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size // 1024} KB): {summary['kpis']}")
    if summary["local"]:
        print(f"Included {summary['local']['attempts']} login attempts from your own honeypot")

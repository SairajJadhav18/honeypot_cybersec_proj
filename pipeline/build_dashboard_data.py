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

import extra_datasets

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


# ---------------------------------------------------------------------------
# Session replay: three real sessions, one per behaviour, step by step.
# The dataset tags ATT&CK techniques per SESSION; the per-COMMAND mapping
# below is my own analyst judgement (lesson 12 explains how it's done).
REPLAY_SESSIONS = {
    "sess_fc0417ae0800": "Backdoor via SSH keys",
    "sess_de6fab4bf03c": "IoT botnet infection over Telnet",
    "sess_4d9c365c02cd": "Reconnaissance: hunting for valuables",
}
TECH = {  # id -> name, from attack.mitre.org
    "T1222.002": "File and Directory Permissions Modification: Linux",
    "T1098.004": "Account Manipulation: SSH Authorized Keys",
    "T1098": "Account Manipulation",
    "T1082": "System Information Discovery",
    "T1016": "System Network Configuration Discovery",
    "T1057": "Process Discovery",
    "T1033": "System Owner/User Discovery",
    "T1497": "Virtualization/Sandbox Evasion",
    "T1105": "Ingress Tool Transfer",
    "T1059.004": "Command and Scripting Interpreter: Unix Shell",
    "T1083": "File and Directory Discovery",
    "T1070.004": "Indicator Removal: File Deletion",
}
# (pattern, technique, plain-English meaning); first match wins, so order matters
STEP_RULES = [
    ("authorized_keys", "T1098.004", "Wipes the SSH key folder and installs the attacker's own key: a backdoor that survives a password change."),
    ("chattr", "T1222.002", "Removes the 'immutable' lock on .ssh so it can be overwritten."),
    ("chpasswd", "T1098", "Changes root's password, locking the real owner out."),
    ("#!/", "T1059.004", "The downloaded script itself, as the fake shell received it: it copies BusyBox and prepares to launch the malware."),
    ("wget", "T1105", "Downloads a script from the attacker's server and pipes it straight into the shell."),
    ("/bin/busybox", "T1059.004", "Checks that BusyBox exists: the toolbox found on almost every router and IoT device."),
    ("rm -f", "T1070.004", "Deletes its test file to leave fewer traces."),
    ("WRITABLE", "T1083", "Tests which folders it can write to, to know where to drop malware."),
    (".testfile", "T1083", "Confirms the test file was written."),
    ("TelegramDesktop", "T1083", "Looks for Telegram session files and SMS modems: data worth stealing or reselling."),
    ("locate", "T1083", "Searches the disk for a specific file, probably a marker left by its own or a rival's malware."),
    ("iner'", "T1057", "Looks for running cryptominers: is someone else already using this machine?"),
    ("ps ", "T1057", "Lists running processes."),
    ("top", "T1057", "Shows running processes and CPU load."),
    ("ifconfig", "T1016", "Reads the network interfaces and addresses."),
    ("/ip cloud", "T1082", "A MikroTik router command: checks whether this is a router."),
    ("which ls", "T1497", "Checks whether 'ls' is a real program or a honeypot's fake."),
    ("cpuinfo", "T1082", "Reads the CPU model and core count: is this machine worth using?"),
    ("free -m", "T1082", "Checks how much memory the machine has."),
    ("uname", "T1082", "Asks for the OS and CPU architecture, to pick the right malware build."),
    ("cat /proc", "T1082", "Peeks at system information under /proc."),
    ("crontab", "T1082", "Lists scheduled jobs, often before adding its own."),
    ("w", "T1033", "Lists who else is logged in: is anyone watching?"),
    ("echo", "T1059.004", "Tests that commands run and output comes back: a scripted shell check."),
]


def map_step(cmd: str):
    c = cmd.strip()
    for needle, tid, text in STEP_RULES:
        if (needle == "w" and c == "w") or (needle != "w" and needle in c):
            return {"cmd": c[:200], "id": tid, "tech": TECH[tid], "help": text}
    if c == "./":
        return {"cmd": c, "id": "T1059.004", "tech": TECH["T1059.004"], "help": "Probes how the shell reacts to running something from the current folder."}
    return {"cmd": c[:200], "id": "", "tech": "", "help": "Moves to another folder." if c.startswith("cd ") else ""}


def build_replays(rows):
    by_id = {r["session_id"]: r for r in rows}
    out = []
    for sid, title in REPLAY_SESSIONS.items():
        r = by_id.get(sid)
        if not r:
            continue
        out.append({"id": sid, "title": title, "label": r["label"], "protocol": r["protocol"],
                    "country": (country(r["src_country"]) or {}).get("name", r["src_country"]),
                    "client": (r.get("client_version") or "not announced (Telnet)").replace("SSH-2.0-", ""),
                    "start": r["start_time"][:19] + "Z", "duration": round(r["duration_s"]),
                    "session_techniques": [t["id"] for t in r["mitre_techniques"]],
                    "steps": [map_step(c) for c in r["commands"] if c.strip()]})
    return out


# ---------------------------------------------------------------------------
# Insights: every number here is computed, never typed in by hand.
def build_insights(rows):
    n = len(rows)
    key = [r for r in rows if r["features"].get("has_ssh_key")]
    top_hassh, top_hassh_n = collections.Counter(r["hassh"] for r in key).most_common(1)[0]
    key_client = collections.Counter(r["client_version"] for r in key if r["hassh"] == top_hassh).most_common(1)[0][0]
    key_ips = len({r["actor_id"] for r in key if r["hassh"] == top_hassh})
    key_cc = len({r["src_country"] for r in key if r["hassh"] == top_hassh})

    botnet = [r for r in rows if r["label"] == "Botnet propagation"]
    persist = [r for r in rows if r["label"] == "Persistence setup"]
    bot_tel = sum(r["protocol"] == "telnet" for r in botnet)
    per_ssh = sum(r["protocol"] == "ssh" for r in persist)

    known = [r for r in rows if r.get("password_charset")]
    simple = sum(r["password_charset"] in ("numeric", "alpha_lower") for r in known)
    numeric = sum(r["password_charset"] == "numeric" for r in known)

    c2 = [r for r in rows if r["c2_url_count"] or r["c2_ip_count"]]
    split = sum(1 for r in c2 if r["c2_differs_from_scanner"])
    return [
        {"big": f"{round(100 * top_hassh_n / len(key))}%",
         "title": "One toolkit planted almost every backdoor",
         "text": f"{top_hassh_n} of the {len(key)} sessions that installed an SSH key used the same client fingerprint "
                 f"(HASSH {top_hassh[:8]}…, {key_client.replace('SSH-2.0-', '')}), yet came from {key_ips} different "
                 f"addresses in {key_cc} countries. That is one botnet, not hundreds of attackers.",
         "so_what": "Block or alert on the fingerprint, not the IP address: IPs rotate, the tool doesn't."},
        {"big": f"{bot_tel}/{len(botnet)}",
         "title": "Telnet is how IoT botnets spread; SSH is for server backdoors",
         "text": f"{bot_tel} of {len(botnet)} botnet-infection sessions arrived over Telnet, while {per_ssh} of "
                 f"{len(persist)} backdoor sessions used SSH. Two different attacker economies use two protocols.",
         "so_what": "Turn Telnet off everywhere. Routers and cameras that still expose it get recruited into botnets."},
        {"big": f"{round(100 * simple / len(known))}%",
         "title": "Half of the passwords that worked were trivially simple",
         "text": f"Of {len(known)} successful logins with a known password type, {simple} used only lowercase letters or "
                 f"only digits ({numeric} were digits only). The publisher hides the passwords themselves, but their shape is clear.",
         "so_what": "Ban password login on internet-facing SSH. Keys only, and no default device passwords."},
        {"big": f"{round(100 * split / len(c2))}%",
         "title": "Attackers scan from one machine and host malware on another",
         "text": f"In {split} of the {len(c2)} sessions that contacted a download server, that server was a different "
                 f"machine from the one attacking. Blocking the scanner's IP does not stop the payload.",
         "so_what": "Watch outbound traffic: a server suddenly running wget or curl to an unknown host is a red flag."},
    ]


def build_feed(rows):
    """A compact list of every session, for the dashboard's sped-up replay feed."""
    feed = []
    for r in sorted(rows, key=lambda r: r["start_time"]):
        c = country(r["src_country"]) if r.get("src_country") else None
        feed.append([r["start_time"][:16].replace("T", " "), c["num"] if c else "", c["name"] if c else "Unknown",
                     r.get("protocol") or "?", r["label"]])
    return feed


def mask_ip(ip: str) -> str:
    """Hide the last part of an address: 203.0.113.57 -> 203.0.113.x"""
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return "unknown"
    if addr.version == 4:
        return ".".join(ip.split(".")[:3]) + ".x"
    return ip.split(":")[0] + ":…"


# Passwords that appear on every public "default credentials" list. Publishing these
# tells nobody anything new. Any other password an attacker types could be a real
# person's reused password (stolen elsewhere and replayed by a bot), so it is never
# published, only its length. This is the rule the site's privacy label declares,
# and pipeline/check_privacy_label.py verifies it. Lesson: lessons/16-privacy-label.md
PUBLIC_DEFAULT_PASSWORDS = {
    "", "root", "toor", "admin", "admin123", "administrator", "password", "123456", "1234",
    "12345", "12345678", "123456789", "1234567890", "111111", "000000", "qwerty", "guest",
    "user", "test", "ubuntu", "raspberry", "pi", "oracle", "support", "ftpuser", "default",
    "changeme", "letmein", "pass", "alpine", "vagrant", "ubnt", "service", "system",
}


def publishable_password(pw: str) -> str:
    """Show well-known default passwords as they are; hide everything else."""
    if pw in PUBLIC_DEFAULT_PASSWORDS:
        return pw
    return f"(hidden, {len(pw)} characters)"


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
        "passwords": top(collections.Counter(publishable_password(e.get("password", ""))
                                             for e in attempts if "password" in e), 8),
        "paths": top(collections.Counter(e.get("path", "") for e in events
                                         if e["service"] == "http" and e["event"] == "request"), 6),
        "commands": top(collections.Counter(e["command"] for e in events if e["event"] == "command"), 8),
        "recent": [{"time": e["time"], "service": e["service"], "src": mask_ip(e["src_ip"]),
                    "username": e.get("username", ""), "password": publishable_password(e.get("password", ""))}
                   for e in sorted(attempts, key=lambda e: e["time"])[-12:]][::-1],
    }


if __name__ == "__main__":
    rows = [json.loads(l) for l in RAW.open(encoding="utf-8") if l.strip()]
    summary = summarise_dataset(rows)
    summary["insights"] = build_insights(rows)
    summary["replays"] = build_replays(rows)
    summary["feed"] = build_feed(rows)
    # Second public dataset (CC0). If its raw files aren't downloaded, keep the last published summary.
    more = extra_datasets.build()
    if more is None and OUT.exists():
        more = json.loads(OUT.read_text(encoding="utf-8")).get("more")
        print("Second dataset not downloaded: kept the previous summary of it" if more else "Second dataset not downloaded")
    if more:
        summary["more"] = more
        summary["kpis"]["sessions_all"] = summary["kpis"]["sessions"] + more["sessions"]
    summary["local"] = summarise_local(LOCAL_LOG)
    summary["generated"] = datetime.now().isoformat(timespec="seconds")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size // 1024} KB): {summary['kpis']}")
    if summary["local"]:
        print(f"Included {summary['local']['attempts']} login attempts from your own honeypot")
    # Check the published files against the privacy label (docs/privacy-label.html).
    import check_privacy_label
    if check_privacy_label.main():
        raise SystemExit("The summary breaks a privacy label promise: fix it before publishing.")

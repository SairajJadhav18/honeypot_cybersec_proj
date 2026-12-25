"""Second public dataset: 2,318 real Cowrie attacker terminal sessions (CC0).

Source: "Cowrie Honeypot TTY Sessions" by ffatty, Hugging Face, CC0 1.0 (public domain):
https://huggingface.co/datasets/ffatty/cowrie-honeypot-tty-sessions
Also on Zenodo: https://doi.org/10.5281/zenodo.24985742  (the publisher asks users to cite Cowrie).

Unlike the first dataset, the publisher left attacker IPs, URLs, SSH keys and the
passwords attackers typed INTACT. So this module never publishes any of them: it keeps
only counts per behaviour, per day and per generic command. The raw CSVs are
downloaded to data/raw/ffatty/ (git-ignored) and are never committed.

It has no country, protocol or login data (only what happened inside the shell),
so it adds sessions, behaviours and commands, not map points.
"""
import collections
import csv
import pathlib
import re
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data/raw/ffatty"

SOURCE = {
    "name": "Cowrie Honeypot TTY Sessions",
    "author": "ffatty",
    "url": "https://huggingface.co/datasets/ffatty/cowrie-honeypot-tty-sessions",
    "license": "CC0 1.0",
    "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "doi": "https://doi.org/10.5281/zenodo.24985742",
    "note": "Terminal recordings only: no country, protocol or login data. The publisher left "
            "attacker IPs, URLs and typed passwords in the raw files, so none of those are used here: "
            "only counts are published.",
}

PASSWORD_CHANGE = re.compile(r"\|\s*(?:passwd|chpasswd)\b")
DOWNLOAD = re.compile(r"\b(?:curl|wget|tftp|ftpget)\s")   # "curl " as a command, not "User-Agent: curl/7"
PROBE = re.compile(r"^(?:GET|POST|HEAD|OPTIONS|INVITE|REGISTER)\b|User-Agent:|Accept(?:-Encoding)?:|"
                   r"Cache-Control:|Content-Type:|<action>|\bSIP/|\bsip:|^\x7fELF|fox\.version", re.I | re.M)
RECON = re.compile(r"\b(?:uname|cpuinfo|lscpu|ifconfig|nproc|free|df|top|ps|w|whoami|id|hostname|"
                   r"locate|ls|pwd|cat /etc/(?:issue|passwd)|echo\b[^|]*(?:TEST|OK))\b")

# category -> (plain-English help, ATT&CK id, ATT&CK name)
CATEGORIES = {
    "Password change": ("Logs in, then pipes a new password into passwd or chpasswd so the real owner is locked out.",
                        "T1098", "Account Manipulation"),
    "Reconnaissance": ("Looks around: OS, CPU, users, processes, to decide if the machine is worth using.",
                       "T1082", "System Information Discovery"),
    "Download and run": ("Fetches a file with curl or wget and runs it.",
                         "T1105", "Ingress Tool Transfer"),
    "Network probe, not a shell": ("Sends web, SIP or other protocol text, or a binary blob, to the SSH port: a scanner, not a person.",
                                   "T1595", "Active Scanning"),
    "Connected, typed nothing": ("Logged in and left without typing anything.", "", ""),
    "Other commands": ("Typed something our rules could not place.", "", ""),
}
# Generic, harmless commands we are willing to list by name.
SHOWABLE = re.compile(r"^(?:uname(?: -[a-z]+)*|cat /proc/cpuinfo|cat /etc/issue|ifconfig|top|w|ls(?: -[a-z]+)?|pwd|"
                      r"hostname(?: -I)?|nproc|lscpu|free -m|df -h|whoami|id|ps|echo SHELL_TEST|echo Hi \| cat -n|"
                      r"/bin/busybox TEST|cd ~|exit|echo SSH_TEST_OK)$")
SHOW_HELP = {"uname": "Asks which OS and CPU type this is.", "cat /proc/cpuinfo": "Reads the CPU model and core count.",
             "ifconfig": "Reads the network setup.", "top": "Looks at running processes and CPU load.",
             "w": "Lists who else is logged in: is anyone watching?", "ls": "Lists files, a first look around.",
             "free -m": "Checks how much memory the machine has.", "nproc": "Counts CPU cores.",
             "lscpu": "Reads CPU details.", "echo SHELL_TEST": "Checks that the shell runs commands and answers.",
             "/bin/busybox TEST": "Checks for BusyBox, the toolbox on most routers and IoT devices.",
             "whoami": "Asks which account it is logged in as."}


def classify(text: str) -> str:
    t = text.strip()
    if not t:
        return "Connected, typed nothing"
    if PASSWORD_CHANGE.search(t):
        return "Password change"
    if DOWNLOAD.search(t):
        return "Download and run"
    if PROBE.search(t):
        return "Network probe, not a shell"
    if RECON.search(t):
        return "Reconnaissance"
    return "Other commands"


def load(raw_dir: pathlib.Path = RAW_DIR):
    sess, ev = raw_dir / "sessions.csv", raw_dir / "events.csv"
    if not (sess.exists() and ev.exists()):
        return None
    csv.field_size_limit(10 ** 9)
    sessions = list(csv.DictReader(sess.open(encoding="utf-8", newline="")))
    typed = collections.defaultdict(list)
    for e in csv.DictReader(ev.open(encoding="utf-8", newline="")):
        if e["direction"] in ("1", "3"):   # attacker -> honeypot
            typed[e["session_id"]].append(e["text"])
    return sessions, typed


def summarise(sessions, typed):
    cats, days, variant = collections.Counter(), collections.Counter(), collections.Counter()
    shown = collections.Counter()
    for s in sessions:
        text = "".join(typed.get(s["session_id"], []))
        c = classify(text)
        cats[c] += 1
        days[s["start"][:10]] += 1
        if c == "Password change":
            variant["chpasswd" if "chpasswd" in text else "passwd"] += 1
            variant["then runs bash" if re.search(r"\|\s*bash\b", text) else "plain"] += 1
        else:
            for line in re.split(r"[\n;&]+", text):
                line = line.strip()
                if SHOWABLE.match(line):
                    shown[line] += 1
    starts = sorted(s["start"] for s in sessions)
    first, last = starts[0][:10], starts[-1][:10]
    n = len(sessions)
    pw = cats["Password change"]
    return {
        "source": SOURCE,
        "sessions": n,
        "first": first, "last": last,
        "days": (datetime.fromisoformat(last) - datetime.fromisoformat(first)).days + 1,
        "daily": [{"d": d, "n": c} for d, c in sorted(days.items())],
        "categories": [{"name": k, "n": v, "help": CATEGORIES[k][0], "id": CATEGORIES[k][1],
                        "tech": CATEGORIES[k][2]} for k, v in cats.most_common()],
        "password_change": {"n": pw, "share": round(100 * pw / n, 1),
                            "chpasswd": variant["chpasswd"], "passwd": variant["passwd"],
                            "runs_bash": variant["then runs bash"]},
        "commands": [{"cmd": c, "n": v, "help": SHOW_HELP.get(c.split(" -")[0], SHOW_HELP.get(c, ""))}
                     for c, v in shown.most_common(10)],
    }


def build(raw_dir: pathlib.Path = RAW_DIR):
    loaded = load(raw_dir)
    return summarise(*loaded) if loaded else None

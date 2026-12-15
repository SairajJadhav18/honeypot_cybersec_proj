# Lesson 2: The fake SSH server (`honeypot/ssh_honeypot.py`)

**SSH** (Secure Shell) is how admins log in to Linux servers remotely. It listens on port 22, and every server on the internet with port 22 open is hit by password-guessing bots within minutes. That makes it the perfect bait.

## How our code works
1. We open a network **socket** and wait for connections (`server.accept()`).
2. Each connection gets its own **thread**, so one slow bot can't block the others.
3. The **paramiko** library speaks the real SSH protocol, so bots can't tell it's fake from the handshake.
4. paramiko calls `check_auth_password(username, password)` for every guess. We **log it** and return `AUTH_FAILED`. Nobody ever gets in, so there is no shell to abuse.

## Details that make it believable (and the security idea behind each)
- **The banner** `SSH-2.0-OpenSSH_8.2p1 Ubuntu...` imitates a common, slightly outdated server. Attackers *fingerprint* services from banners; a weird one would give the honeypot away.
- **A stable host key** saved to disk. Real servers keep the same key. A key that changes at every restart is a classic honeypot tell.
- **Port 2222, not 22.** Ports below 1024 need root. We never run as root (Lesson 6). On a real deployment you'd forward 22 → 2222 with the firewall.

## Read the log line it writes
```json
{"time": "2026-12-15T18:59:06+00:00", "service": "ssh", "src_ip": "127.0.0.1", "event": "login_attempt", "username": "root", "password": "root", "success": false}
```
One JSON object per line (**JSON Lines**). Security tools (Splunk, Elastic, jq) love this format because each line is complete on its own.

**Try it:** run the honeypot (see README), then in another terminal `ssh -p 2222 root@127.0.0.1` and type any password. Watch it appear in `logs/events.jsonl`.

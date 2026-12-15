# Lesson 6: Keeping the honeypot contained (Docker)

A honeypot invites attackers, so assume the worst: *what if my code has a bug they can exploit?* The answer is **defence in depth**, several layers so that one failure isn't a disaster. Every line in `docker-compose.yml` and the `Dockerfile` is one layer:

| Setting | What it stops |
|---|---|
| `127.0.0.1:2222:2222` | Only your own computer can connect. Nothing from your Wi-Fi or the internet. |
| `USER honeypot` (non-root) | A successful exploit lands in an account with almost no power. |
| `read_only: true` | The attacker can't modify the program or install tools. |
| `cap_drop: [ALL]` | Removes Linux "capabilities" like changing network settings. |
| `no-new-privileges` | Blocks tricks that escalate to root. |
| `mem_limit`, `pids_limit` | A flood of connections can't freeze your machine. |
| `python:3.12-slim` base | Fewer installed packages = fewer things to abuse. |
| Only `./logs` is shared | The container can't see any other file on your computer. |

This is the **principle of least privilege**: give a program exactly the access it needs and nothing more. It's one of the most-asked concepts in security interviews.

## If you later put it on the internet
Use a separate, cheap cloud VM with nothing else on it, move the real SSH admin port elsewhere, keep the VM patched, and set a billing alert. Never run a honeypot on your home network or a machine with personal data.

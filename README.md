# Honeypot: what attackers do after breaking into a server

**Live dashboard:** https://sairajjadhav18.github.io/honeypot/

A beginner-built cybersecurity project, made to learn from and to show:

- **A honeypot I wrote in Python**: a fake SSH server and a fake web admin login that look real, reject every login, and log every attempt as JSON.
- **A hardened Docker setup**: non-root, read-only, all Linux capabilities dropped, bound to localhost only.
- **Real attack data**: 611 attacker sessions from a public Cowrie honeypot dataset (Hugging Face, CC BY 4.0).
- **A data pipeline** that anonymises and summarises logs, and **an interactive D3 dashboard**: world map, attack timeline, attack types, MITRE ATT&CK techniques, and the attackers' commands explained.

![Pipeline](https://img.shields.io/badge/Python-3.12-blue) ![Docker](https://img.shields.io/badge/Docker-hardened-2496ED) ![D3](https://img.shields.io/badge/D3.js-v7-F9A03C)

## Architecture
```
 ┌─────────── Docker container (localhost only) ───────────┐
 │  ssh_honeypot.py  :2222   ─┐                            │
 │  web_honeypot.py  :8080   ─┴─> logs/events.jsonl        │
 └─────────────────────────────────────────────────────────┘
          + public Cowrie dataset (Hugging Face)
                        │
          pipeline/build_dashboard_data.py   (anonymise + summarise)
                        │
               docs/data/summary.json
                        │
            docs/index.html  (D3 dashboard on GitHub Pages)
```

## Run it yourself
Needs Python 3.10+ and Docker Desktop.
```bash
git clone https://github.com/SairajJadhav18/honeypot.git && cd honeypot
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1. start the honeypot (Docker)
mkdir -p logs && docker compose up -d --build
docker compose logs -f            # watch attempts live (Ctrl+C to stop watching)

# 2. attack it (only ever your own machine)
python pipeline/attack_simulator.py
ssh -p 2222 root@127.0.0.1        # or try it by hand: any password is rejected and logged
# open http://127.0.0.1:8080/admin and "log in"

# 3. rebuild the dashboard data and view it
python pipeline/download_dataset.py      # fetch the public dataset (already included)
python pipeline/build_dashboard_data.py
python -m http.server -d docs 8000       # open http://localhost:8000

# 4. stop the honeypot
docker compose down
```
No Docker? `cd honeypot && HONEYPOT_LOG=../logs/events.jsonl SSH_HOST_KEY=../logs/ssh_host_key python main.py`.

## Learn as you go
The `lessons/` folder explains every part for beginners:

1. [What a honeypot is](lessons/01-what-is-a-honeypot.md)
2. [The fake SSH server](lessons/02-ssh-honeypot.md)
3. [The fake web login](lessons/03-web-honeypot.md)
4. [The data pipeline, datasets and privacy](lessons/04-data-pipeline.md)
5. [Attacking your own honeypot](lessons/05-test-your-honeypot.md)
6. [Containment with Docker](lessons/06-docker-isolation.md)
7. [Reading the dashboard and MITRE ATT&CK](lessons/07-reading-the-dashboard.md)
8. [Publishing on GitHub Pages](lessons/08-publish-on-github-pages.md)

## Safety
The honeypot never executes attacker input, is reachable only from this computer, and runs in a locked-down container. The simulator refuses any target but `127.0.0.1`. Published data contains no raw IPs or passwords.

## Credits
- Attack data: [Cowrie SSH/Telnet Honeypot, AI-Ready Attack Sessions (free sample)](https://huggingface.co/datasets/elsiddik/cowrie-honeypot-ai-sample) by Elsiddik, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Map: Natural Earth via [world-atlas](https://github.com/topojson/world-atlas). Charts: [D3](https://d3js.org) and [topojson-client](https://github.com/topojson/topojson-client) (ISC licence).

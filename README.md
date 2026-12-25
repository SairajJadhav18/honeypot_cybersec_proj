# Honeypot: what attackers do after breaking into a server

**Live dashboard:** https://sairajjadhav18.github.io/honeypot_cybersec_proj/ · **Threat report:** [report.html](https://sairajjadhav18.github.io/honeypot_cybersec_proj/report.html) · **Privacy label:** [privacy-label.html](https://sairajjadhav18.github.io/honeypot_cybersec_proj/privacy-label.html) · **Related research:** [research.html](https://sairajjadhav18.github.io/honeypot_cybersec_proj/research.html)

A beginner-built cybersecurity project, made to learn from and to show:

- **A honeypot I wrote in Python**: a fake SSH server and a fake web admin login that look real, reject every login, and log every attempt as JSON.
- **Cowrie** (optional, one command): the industry-standard SSH/Telnet honeypot, run alongside mine, with its logs merged into the same pipeline.
- **A hardened Docker setup**: non-root, read-only, all Linux capabilities dropped, bound to localhost only.
- **Real attack data**: 611 attacker sessions from a public Cowrie honeypot dataset (Hugging Face, CC BY 4.0), plus 2,318 terminal sessions from a second one (Hugging Face, CC0): 2,929 in total.
- **A data pipeline** that anonymises and summarises logs, and **an interactive D3 dashboard**: a draggable 3D globe with a live attack replay, four data-backed findings, a step-by-step attacker session replay, attack timeline, attack types, MITRE ATT&CK techniques, and the attackers' commands explained.
- **Day and night forest themes, a parallax forest, a guided tour and a scripted help chat** (the theme choice is kept in this tab only, via session storage; no cookies, no third-party requests; see lesson 17).
- **A privacy label for the honeypot**, designed with my usable-privacy research on app store privacy labels and **checked by code** against what the site actually publishes.

![Pipeline](https://img.shields.io/badge/Python-3.12-blue) ![Docker](https://img.shields.io/badge/Docker-hardened-2496ED) ![D3](https://img.shields.io/badge/D3.js-v7-F9A03C)

## Architecture
![Isometric architecture: hooded attacker, honey pot in Docker, database of JSON logs, Python pipeline with public dataset, 3D globe dashboard](docs/architecture.svg)

## Key findings
From 611 real attacker sessions (details in the [threat report](https://sairajjadhav18.github.io/honeypot_cybersec_proj/report.html)):
- **91%** of SSH-key backdoors came from **one toolkit** (same HASSH fingerprint) rotating through 126 IPs in 36 countries.
- **147 of 150** IoT-botnet infections came over **Telnet**; all 150 server backdoors used **SSH**.
- **50%** of passwords that worked were lowercase-only or digits-only.
- In **94%** of sessions that contacted a download server, that server was a different machine from the attacker.

## Run it yourself
Needs Python 3.10+ and Docker Desktop.
```bash
git clone https://github.com/SairajJadhav18/honeypot_cybersec_proj.git && cd honeypot_cybersec_proj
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

# optional: also run Cowrie (lesson 9)
docker compose --profile cowrie up -d && python pipeline/attack_simulator.py --cowrie

# 4. stop the honeypots
docker compose --profile cowrie down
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
9. [Cowrie, and the checklist for going live](lessons/09-cowrie-and-going-live.md)
10. [Reading the research: four IEEE papers](lessons/10-research-papers.md)
11. [Drawing an architecture diagram](lessons/11-architecture-diagrams.md)
12. [Replaying a session and mapping it to MITRE ATT&CK](lessons/12-session-replay-and-attack-mapping.md)
13. [Turning data into findings](lessons/13-finding-insights.md)
14. [Writing a SOC threat report](lessons/14-writing-a-threat-report.md)
15. [Recording a demo video for LinkedIn](lessons/15-recording-a-demo-video.md)
16. [A privacy label for your honeypot, checked by code](lessons/16-privacy-label.md)

## Research
The design draws on four IEEE papers, summarised on the dashboard and in [lesson 10](lessons/10-research-papers.md): Spitzner (ACSAC 2003), Thom et al. (CCWC 2021), Shamsi et al. (EuroS&PW 2022) and Otal & Canbaz (CNS 2024).

It is also linked to my own research, *Can you trust this app? Privacy labels and user understanding* (CSCI 4169, Usable Security and Privacy), on [research.html](docs/research.html). The honeypot's [privacy label](docs/privacy-label.html) puts that research's design fixes into practice ([lesson 16](lessons/16-privacy-label.md)).

## Safety
The honeypot never executes attacker input, is reachable only from this computer, and runs in a locked-down container. The simulator refuses any target but `127.0.0.1`. Published data contains no full IPs, and no passwords except well-known defaults; `pipeline/check_privacy_label.py` verifies this on every build.

## Credits
- Attack data: [Cowrie SSH/Telnet Honeypot, AI-Ready Attack Sessions (free sample)](https://huggingface.co/datasets/elsiddik/cowrie-honeypot-ai-sample) by Elsiddik, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Second dataset: [Cowrie Honeypot TTY Sessions](https://huggingface.co/datasets/ffatty/cowrie-honeypot-tty-sessions) by ffatty, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) ([Zenodo](https://doi.org/10.5281/zenodo.24985742)).
- Map: Natural Earth via [world-atlas](https://github.com/topojson/world-atlas). Charts: [D3](https://d3js.org) and [topojson-client](https://github.com/topojson/topojson-client) (ISC licence).
- Fonts: [Inter](https://github.com/rsms/inter) and [Source Serif 4](https://github.com/adobe-fonts/source-serif), SIL Open Font License 1.1, self-hosted in `docs/vendor/fonts/`.

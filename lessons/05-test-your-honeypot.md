# Lesson 5: Attack your own honeypot (`pipeline/attack_simulator.py`)

Security engineers test their detections by simulating the attack they expect. This is called **purple teaming** (red team attacks, blue team watches).

The simulator behaves like the bots in the dataset: it probes admin URLs, then tries classic default credentials (`root/root`, `admin/admin`, `pi/raspberry`...) over SSH and HTTP.

## The legal and ethical rule
Only test systems **you own or have written permission to test**. Running password-guessing tools against anyone else's system is a crime in most countries (e.g. the Computer Misuse Act in the UK, the CFAA in the US, the IT Act in India), even if you "didn't mean any harm". That's why the simulator refuses any target except `127.0.0.1`.

## Reading your logs like an analyst
With `jq` (a command-line JSON tool):
```bash
# every login attempt
jq -c 'select(.event=="login_attempt") | {service,username,password}' logs/events.jsonl
# most-tried usernames
jq -r 'select(.event=="login_attempt") | .username' logs/events.jsonl | sort | uniq -c | sort -rn
```
In Python: `pandas.read_json("logs/events.jsonl", lines=True)`.

**Checkpoint:** after a test run you should see 16 SSH and 16 HTTP login attempts, all `"success": false`. If anything says success, stop: something is wrong.

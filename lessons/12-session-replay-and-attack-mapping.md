# Lesson 12: Replaying a session and mapping it to MITRE ATT&CK

The dashboard's "Watch one attack" section replays three real sessions command by command. This is what incident responders do with a compromised server's shell history: rebuild the timeline and label each step.

## How to map a command to ATT&CK, step by step
1. **Ask what the command achieves**, not what it is. `uname -m` prints the CPU architecture; the attacker wants that to pick the right malware build. That's *discovery*.
2. **Find the tactic** (the "why" column on attack.mitre.org): Discovery, Persistence, Defense Evasion, Command and Control...
3. **Find the technique inside it:** System Information Discovery = **T1082**.
4. **Use a sub-technique when one fits:** writing `authorized_keys` isn't just Account Manipulation (T1098). It's **T1098.004 SSH Authorized Keys**.
5. **Be honest about uncertainty.** `crontab -l` only *lists* jobs. I mapped it to Discovery (T1082), not Persistence (T1053.003), because nothing was scheduled yet.

The dataset tags techniques per **session**. The per-**command** labels are mine, defined in `STEP_RULES` in `pipeline/build_dashboard_data.py`. Open it: each rule is a pattern, a technique ID and a plain-English explanation. Order matters, because the first match wins.

## What the three sessions teach
- **Backdoor via SSH keys:** unlocks `.ssh` (`chattr -ia`), installs its key, changes root's password, *then* looks around. Persistence comes first because the access is the product being sold.
- **IoT botnet over Telnet:** checks for BusyBox, finds a writable folder, deletes its test file, downloads a script and pipes it into `sh`. The classic Mirai-family pattern.
- **Reconnaissance:** checks whether it's a MikroTik router, looks for *rival* cryptominers and hunts for Telegram session files and SMS modems. Attackers compete with each other for compromised machines.

**Try it:** pick a session in `data/raw/cowrie_sample_sessions.jsonl` (search for `"Proxy / tunnel abuse"`), map each command yourself, then compare with the dataset's `mitre_techniques`.

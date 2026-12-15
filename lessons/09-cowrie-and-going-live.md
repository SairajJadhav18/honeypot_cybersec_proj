# Lesson 9: Cowrie, and the checklist for going live

You found a solid guide for building a Cowrie honeypot. This lesson runs Cowrie next to our own honeypot and maps each step of that guide to what this project already does.

## Why run both?
| | Our honeypot | Cowrie |
|---|---|---|
| Interaction | Low: every login rejected | Medium: some logins "succeed" into a **fake** shell |
| What you learn | Who attacks, which passwords | Also what they **do** after getting in |
| Why it's on your CV | You wrote it, so you understand every line | Industry-standard tool used by real SOCs and researchers |

Being able to say "I wrote a simple honeypot to understand the protocol, then deployed Cowrie for deeper visibility" is a strong interview answer. The public dataset on the dashboard was captured by Cowrie too, so your lab data and the real data line up.

## Run Cowrie (still local only)
```bash
mkdir -p logs/cowrie
# Linux/macOS only: Cowrie runs as user 999 inside the container and must be able to write its logs
sudo chown 999:999 logs/cowrie
docker compose --profile cowrie up -d       # starts both honeypots
python pipeline/attack_simulator.py --cowrie
ssh -p 2223 root@127.0.0.1                  # try it yourself; most passwords for root are "accepted"
```
Inside, type `uname -a` or `ls /`: it all looks real, but it's an emulated filesystem. Nothing runs on your computer. Then `python pipeline/build_dashboard_data.py`: the pipeline translates Cowrie's `cowrie.json` events (`cowrie.login.failed`, `cowrie.command.input`...) into the same format as our own logs. Merging different log formats into one schema is called **normalisation**, and it's a daily task for SOC analysts.

Cowrie ships on a **distroless** base image: there's no shell or package manager inside, so even a real breakout gives an attacker almost nothing to work with.

## Your research, mapped to this project
| Step from your guide | Why it matters | Where it is here |
|---|---|---|
| Isolate: separate network or cloud VM | A breakout must not reach your real devices | Containers bound to `127.0.0.1`, capabilities dropped (Lesson 6). Going live = a dedicated VM. |
| Protect management access: move real SSH off port 22, allow only your IP | Attackers should hit the honeypot, never your real admin login | Local only for now. On a VM: real SSH on e.g. port 50022 with a firewall rule for your IP only, and the honeypot on 22. |
| Plan quick resets: scripts or snapshots | Assume compromise; rebuild in minutes | `docker compose down && docker compose up -d` rebuilds from a clean image. On a VM, also take a snapshot. |
| Customise the lure: believable hostname | A default name is a honeypot giveaway | `COWRIE_HONEYPOT_HOSTNAME=backup-srv01`, and our own honeypot imitates a normal Ubuntu banner (Lesson 2). |
| Watch the logs | That's the whole point | `docker compose logs -f`, `jq` (Lesson 5), and the dashboard. |
| Ship logs off-host (e.g. Elastic Stack) | If the honeypot is compromised, its local logs can't be trusted | Next step: forward `cowrie.json` to Elastic or Splunk Free. A great "version 2". |

## If you decide to go live later
That's a change from our "local only" decision, so treat it as its own project: a cheap VM with nothing else on it, a billing alert, the steps above, and a plan to wipe it if anything looks wrong. Read your cloud provider's terms first: most allow honeypots but not hosting malware, so never let a honeypot *store* the files attackers try to download where they could be served onward.

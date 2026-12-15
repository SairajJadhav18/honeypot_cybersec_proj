# Lesson 7: Reading the dashboard like an analyst

## MITRE ATT&CK
MITRE ATT&CK (attack.mitre.org) is a free, global catalogue of attacker behaviour. Each technique has an ID. Mapping what you see to ATT&CK lets any security team understand your findings instantly. The top ones in our data:

| ID | Technique | What it looked like in the data |
|---|---|---|
| T1078 | Valid Accounts | Logging in with a guessed password |
| T1082 | System Information Discovery | `uname -a`, `cat /proc/cpuinfo` |
| T1105 | Ingress Tool Transfer | `wget`/`curl` downloading malware |
| T1098.004 | SSH Authorized Keys | Overwriting `~/.ssh/authorized_keys` with the attacker's key |
| T1070.004 | File Deletion | Deleting their own files to hide |

## The story the data tells (your interview talking points)
1. **It's automated.** Clients are scripting libraries (libssh, Go), not people at a keyboard.
2. **Recon first.** Bots count CPU cores and check the architecture: is this box worth mining crypto on, and which malware build fits it?
3. **Persistence fast.** `chattr -ia .ssh` then replacing `authorized_keys` is a backdoor that survives a password change.
4. **IoT shell escapes.** Commands like `enable`, `system`, `linuxshell` are aimed at routers and cameras (Mirai-style botnets), which is why Telnet is still so heavily attacked.

## What defenders should do about it (blue-team takeaways)
- Disable password login for SSH; use keys only. Every attack here started with a guessed password.
- Never ship devices with default credentials; turn off Telnet entirely.
- Monitor for changes to `~/.ssh/authorized_keys` and for `chattr` use.
- Alert on unexpected outbound `wget`/`curl` from servers.

Saying "here's what I saw, here's the ATT&CK mapping, here's how I'd detect or prevent it" is exactly how a SOC analyst works.

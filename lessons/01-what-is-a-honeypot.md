# Lesson 1: What a honeypot is, and why defenders use them

A **honeypot** is a system that looks like a real, slightly careless target but has no real users and no real data. Because nobody legitimate has any reason to touch it, *every* connection is suspicious by definition. That gives defenders three things that are hard to get any other way:

1. **Threat intelligence.** You see the exact passwords, tools and commands attackers use today, not last year.
2. **Early warning.** Inside a company network, a honeypot that suddenly receives a login means someone is already moving around inside. Real-world name: a *canary* or *deception* system.
3. **Zero false positives.** Normal monitoring drowns in harmless traffic. A honeypot alert is almost always real.

## Low vs high interaction

| Type | What the attacker gets | Risk | Example |
|---|---|---|---|
| Low interaction | A fake login prompt. Nothing behind it. | Very low | **Ours**, OpenCanary |
| Medium interaction | A fake shell that pretends to run commands | Low | Cowrie (the source of our public dataset) |
| High interaction | A real operating system, heavily monitored | High: it can really be taken over | Research labs |

We built a **low-interaction** honeypot: it records who knocks and which keys they try, but it never opens the door. The public dataset comes from **Cowrie**, a medium-interaction honeypot that pretends to let attackers in, so it also shows what they do *after* logging in. Combining both is a nice point to make in an interview: "I built the low-interaction side myself, and used medium-interaction data to study post-exploitation behaviour."

## Words to know
- **Brute force:** trying many username/password pairs until one works.
- **Botnet:** thousands of hacked machines controlled together. Most attacks you'll see are bots, not humans.
- **IOC (indicator of compromise):** a clue an attack happened, e.g. an IP address, a file hash, a command.
- **TTP (tactics, techniques, procedures):** *how* attackers operate. MITRE ATT&CK is the catalogue of TTPs (Lesson 7).

**Try it:** write one sentence explaining a honeypot to a non-technical friend. If you can, you can explain it to a recruiter.

# Lesson 13: Turning data into findings

Recruiters care more about **analysis** than tools. A chart shows *what*; a finding says *so what*.

## The formula for a finding
**Number → observation → meaning → action.**
> "91% of backdoor sessions used the same SSH client fingerprint, from 126 IPs in 36 countries. That's one botnet rotating IPs, so defenders should block the fingerprint, not the IPs."

Each of the four findings on the dashboard follows this shape, and every number is **computed** in `build_insights()` in the pipeline, never typed by hand. If the data changes, the findings update, and you can never accidentally overstate a number.

## How I found them (the analyst's process)
1. **Start with a question**, e.g. "are the backdoor sessions from many attackers or one?"
2. **Group and count** (`collections.Counter` in Python, `GROUP BY` in SQL). Grouping backdoor sessions by HASSH gave one value with 135 of 148.
3. **Cross two dimensions:** attack type × protocol showed Telnet = botnets, SSH = backdoors.
4. **Check against the data's limits:** the sample is *balanced by type*, so I compare **within** types ("147 of 150 botnet sessions"), never "botnets are 25% of attacks".

## Two ideas we had to drop, and why that matters
- *"The most common password was admin."* This dataset doesn't publish passwords (privacy), only their *shape*. So the finding became "50% were lowercase-only or digits-only". Your own honeypot's logs do capture passwords, but those came from our simulator, so they're not real-world evidence.
- *"Most attacks dropped crypto miners."* Zero sessions in this sample were labelled Cryptomining. Bots *checked* for CPU power and for rival miners, but we can't claim they installed one.

Being able to say "I checked, the data didn't support it, here's what it did show" is exactly what interviewers look for.

## What is HASSH?
A fingerprint of an SSH client, made by hashing the encryption algorithms it offers during the handshake. Different tools offer different lists, so the hash identifies the *tool* even when the IP address changes. It was created by Salesforce and is widely used in threat hunting.

# Lesson 16: A privacy label for your honeypot (and linking it to research)

A honeypot is a machine built to record strangers. That makes it a data collector, just like an app, and the same privacy questions apply: what do you collect, why, how long do you keep it, and what do you publish? This lesson turns those answers into a **privacy label** and uses my research on app privacy labels (`docs/research.html`) to design it.

Pages: `docs/privacy-label.html` (the label) and `docs/research.html` (the research). Code: `pipeline/check_privacy_label.py`.

## Why bother? A honeypot's data is about people
- **IP addresses** are personal data in many laws (for example the GDPR in Europe). The machine attacking you is often someone's hacked router, so its owner may be a victim too.
- **Passwords** bots try are often real passwords stolen in earlier breaches and replayed ("credential stuffing"). Publishing one could hurt a stranger who still uses it.
- Security teams handle this kind of data every day. Showing that you think about it is a skill recruiters look for, and it is the bridge between this project and usable-privacy research.

## Step 1: Inventory what you collect
Read your own logging code and list every field. For this project that's `honeypot/event_log.py`, `ssh_honeypot.py` and `web_honeypot.py`: IP address, usernames, passwords, web paths, User-Agent, SSH client version, time, and (Cowrie only) commands. You can't label what you haven't listed.

## Step 2: Decide what's public, and write it into code
A promise in a web page is easy to break by accident. So the rules live in `pipeline/build_dashboard_data.py`:
- `mask_ip()` hides the last part of an address: `203.0.113.57` → `203.0.113.x`.
- `publishable_password()` shows a password only if it's on `PUBLIC_DEFAULT_PASSWORDS`, a fixed list of famous defaults like `123456` and `raspberry`. Anything else becomes `(hidden, 10 characters)`. Defaults teach people what to change; anything else might be a real person's password.

**Something we found while doing this:** before this lesson, the dashboard's safety section said "published data holds no passwords", but the lab section did show passwords (from the simulator, so harmless). If the honeypot had ever run live, real attacker passwords would have been published. That is exactly the gap my research warns about: a label that doesn't match behaviour. The rule above closes it.

## Step 3: Write the label in layers
The design follows the fixes from my research:

| Research finding | Design choice on the label |
|---|---|
| People skip long text; two kinds of readers (convenience-driven, privacy-conscious) | A five-second summary at the top, a full table below, questions you can expand |
| Technical terms confuse people (Keswani et al., 2025; Zhang et al., 2022) | Plain words, an example for every data type, a glossary |
| Risky items get lost among routine ones | Passwords and IP addresses marked in red as "Sensitive" |
| Users compare apps using App Store categories | Each row names the closest App Store category, so it can be compared with a real app |
| Labels depend on honest developers | Claims checked by code (step 4), and an honest list of what can't be checked |

A finding of our own: App Store labels have **no category for passwords**, so our closest match is "Other data". That's a small, real gap in the label format.

## Step 4: Verify the label automatically
Real app labels are self-reported. Ours is checked. `pipeline/check_privacy_label.py` reads the files that actually get published in `docs/` and tests five claims:
1. No full IP address in the published data.
2. No password unless it's a well-known default.
3. No page loads anything from another website (this is why the fonts are now self-hosted in `docs/vendor/fonts/` instead of loaded from Google Fonts, which would send every visitor's IP address to Google).
4. No cookies, local storage or analytics code. The one exception is a day/night note in `sessionStorage` (this tab only, cleared on close); the checker allows that exact key and nothing else.
5. The published summary holds counts, not raw log records.

It runs automatically at the end of `build_dashboard_data.py`, refuses to finish if a claim fails, and writes `docs/data/label-check.json`, which the label page shows as PASS/FAIL. Try breaking it:
```bash
python pipeline/check_privacy_label.py        # 5 of 5 PASS
# edit docs/data/summary.json and put a real-looking IP like 8.8.4.4 in "recent"
python pipeline/check_privacy_label.py        # FAIL, exit code 1
git checkout docs/data/summary.json           # put it back
```

## Step 5: Be honest about the limits
Some promises can't be checked from the website, such as how long logs stay on your computer. The label says so. Admitting that earns the right amount of trust instead of too much, which is the "miscalibrated trust" problem from the research (Bradbury et al., 2022).

## Talking about it in an interview
> "My honeypot collects IP addresses and passwords from strangers, so I treated it like an app that needs a privacy label. I designed the label using my usable-privacy research: layered, plain language, sensitive data highlighted. Then, because research shows labels are often wrong, I wrote a script that checks the label against what the site actually publishes. Building it uncovered a real gap where the site said it published no passwords but did, and I fixed that in the pipeline."

## Try it yourself
- Add a retention rule: a script that deletes log lines older than 30 days, then update the "Kept" card.
- Compare our label with the App Store label of an app you use. Which categories match? Which are missing?

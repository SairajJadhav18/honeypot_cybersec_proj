# Lesson 8: Publishing on GitHub Pages

GitHub Pages hosts static websites for free at `https://<username>.github.io/<repo>/`.

1. Make the repository **public** (Settings → General → Danger Zone → Change visibility). Free accounts can only use Pages on public repos, and recruiters need to see the code anyway.
2. Settings → **Pages** → Source: *Deploy from a branch* → Branch: `main`, folder: `/docs` → Save.
3. Wait a minute, then visit `https://sairajjadhav18.github.io/honeypot_cybersec_proj/`.

## Before you make it public: a security check
- `.gitignore` excludes `logs/`, so raw logs and the SSH host key never get committed. Run `git status` and make sure no `logs/` file is listed.
- Never commit API keys or passwords. If you ever do by accident, consider them leaked and change them: deleting the commit is not enough.

## Updating the site
Run the honeypot and simulator, then `python pipeline/build_dashboard_data.py`, commit `docs/data/summary.json` and push. Pages redeploys automatically.

## On your resume
> **Honeypot threat-intelligence dashboard** (Python, Docker, D3.js): Built a low-interaction SSH and web honeypot in a hardened container; analysed 611 real attacker sessions, mapped behaviour to MITRE ATT&CK and published an interactive dashboard. *Live: link · Code: link*

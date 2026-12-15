# Lesson 15: Recording a 30 to 60 second demo for LinkedIn

Video gets far more reach on LinkedIn than a link. The dashboard has a **demo mode** made for recording: open the live site with `#demo` on the end of the address:

`https://sairajjadhav18.github.io/honeypot_cybersec_proj/#demo`

It hides the navigation, scrolls to the globe and starts the **attack replay**: every captured session in time order, sped up, each one pinging its country on the globe.

## Recording on Windows (free, built in)
- **Xbox Game Bar:** press `Win + Alt + R` to start and stop recording the current window. Videos save to `Videos\Captures`.
- Or **Snipping Tool** (Windows 11): `Win + Shift + S` → choose the video icon → select an area.
- For more control, use **OBS Studio** (free): add a *Window Capture* source, record at 1920×1080, 30 fps.

## A 45-second script
| Time | Show | Say (or caption) |
|---|---|---|
| 0–5 s | Globe spinning, replay feed running | "I built a honeypot: a fake server that exists to be attacked." |
| 5–15 s | Drag the globe, hover Pakistan and the US | "611 real attacks from 50 countries, all automated bots." |
| 15–25 s | Scroll to the four findings | "91% of backdoors came from one toolkit rotating through 126 IPs." |
| 25–38 s | Session replay: press Play on "Backdoor via SSH keys" | "Here's one attack, step by step, mapped to MITRE ATT&CK." |
| 38–45 s | Terminal: run `attack_simulator.py`, logs scrolling | "And my own Python honeypot catching a simulated brute-force attack." |

## Tips
- **Captions matter:** most people watch LinkedIn with the sound off. Add text in the LinkedIn editor, or use CapCut (free).
- Set the browser zoom to 110–125% so text is readable on phones.
- Close other tabs and notifications first (Windows: Focus Assist).
- Keep it under 60 seconds and lead with the globe: the first 2 seconds decide whether people keep watching.

## A post to go with it
> I built a honeypot, a decoy server designed to be attacked, to learn how real attackers operate.
> 🔹 Python SSH and web honeypots in a hardened Docker container
> 🔹 611 real attacks analysed and mapped to MITRE ATT&CK
> 🔹 Key finding: 91% of SSH backdoors came from one toolkit rotating through 126 IPs, so fingerprints beat IP blocklists
> Live dashboard: [link] · Code: [link]
> #cybersecurity #honeypot #threatintelligence #SOC

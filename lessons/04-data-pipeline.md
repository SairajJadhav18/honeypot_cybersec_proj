# Lesson 4: From raw logs to a public dashboard (`pipeline/`)

Raw logs are messy and can be **sensitive**. A data pipeline turns them into something clean and safe to publish.

```
public dataset (Hugging Face) ─┐
                               ├─> build_dashboard_data.py ─> docs/data/summary.json ─> website
your honeypot logs/events.jsonl┘
```

## Where the real data comes from
We use **"Cowrie SSH/Telnet Honeypot, AI-Ready Attack Sessions (free sample)"** on Hugging Face: 611 real attacker sessions, Aug to Dec 2026, licensed **CC BY 4.0**. That licence lets us reuse it *if we credit the author*, which the dashboard footer does. Always check a dataset's licence before publishing anything built on it. The full version of that dataset is gated (you must request access), so we use the open sample.

Other places to find security data: Kaggle (e.g. the classic 2013 AWS honeypot dataset, which needs a free Kaggle account and API key), Mendeley Data, IEEE DataPort.

> **What about FastAPI?** FastAPI is not a data source. It's a Python framework for building web **APIs**. You'd use it if you wanted a server that *serves* your honeypot data live (e.g. `GET /api/attacks`). Our site is *static* (plain files on GitHub Pages), which is free, fast and has nothing to hack. A FastAPI backend is a great "version 2" idea once you run a live honeypot.

## Privacy steps in the pipeline
- The public dataset already replaced IPs with hashed IDs and removed passwords, malware and attacker servers.
- For our own logs, `mask_ip()` turns `203.0.113.57` into `203.0.113.x` before anything is published.
- We publish **counts**, not raw records. The website never sees raw logs.

## Analysis choices worth explaining in an interview
- Commands are counted **once per session**, so one chatty bot can't dominate the chart.
- The sample was **balanced by attack type** by its publisher, so we say on the page that the type mix shows variety, not real-world frequency. Being honest about your data's limits is a sign of a good analyst.
- Country = where the connecting machine is, not where the attacker lives (VPNs, hacked machines, cloud servers).

**Try it:** `python pipeline/build_dashboard_data.py`, then open `docs/data/summary.json` and find the numbers you see on the dashboard.

"""Download the public honeypot dataset the dashboard is built on.

Source: "Cowrie SSH/Telnet Honeypot - AI-Ready Attack Sessions (Free Sample)"
by Elsiddik, Hugging Face, licensed CC BY 4.0:
https://huggingface.co/datasets/elsiddik/cowrie-honeypot-ai-sample

611 real attacker sessions captured by an internet-facing Cowrie honeypot between
2026-08-30 and 2026-12-01. The publisher already removed IP addresses,
credentials, C2 URLs and malware, so the data is safe to publish.

Usage:  python pipeline/download_dataset.py
"""
import pathlib
import urllib.request

URL = ("https://huggingface.co/datasets/elsiddik/cowrie-honeypot-ai-sample"
       "/resolve/main/data/sessions.jsonl")
OUT = pathlib.Path(__file__).resolve().parent.parent / "data/raw/cowrie_sample_sessions.jsonl"

if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {URL}")
    urllib.request.urlretrieve(URL, OUT)
    lines = sum(1 for _ in OUT.open(encoding="utf-8"))
    print(f"Saved {lines} sessions to {OUT}")

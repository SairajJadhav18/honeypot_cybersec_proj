# Raw data

`cowrie_sample_sessions.jsonl`: [Cowrie SSH/Telnet Honeypot, AI-Ready Attack Sessions (free sample)](https://huggingface.co/datasets/elsiddik/cowrie-honeypot-ai-sample) by Elsiddik, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Unmodified copy; re-download with `python pipeline/download_dataset.py`.

`ffatty/` (git-ignored, not in the repo): [Cowrie Honeypot TTY Sessions](https://huggingface.co/datasets/ffatty/cowrie-honeypot-tty-sessions) by ffatty, CC0 1.0. Its raw files contain attacker IPs and typed passwords, so they are downloaded by `python pipeline/download_dataset.py` and never committed. The pipeline publishes counts only.

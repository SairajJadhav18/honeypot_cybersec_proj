# Lesson 10: Reading the research (four IEEE papers)

Reading papers is how security professionals learn what works. You don't need to read every line: read the **abstract**, the **setup** (what they deployed, where, for how long), the **results** and the **limitations**. Each paper below is in the dashboard's "What the research says" section. All DOIs were checked against Crossref.

---

### 1. Spitzner (2003): *Honeypots: catching the insider threat*
19th Annual Computer Security Applications Conference (ACSAC), IEEE, pp. 170–179. [doi:10.1109/CSAC.2003.1254322](https://doi.org/10.1109/CSAC.2003.1254322)

- **The idea:** honeypots had mostly been used to detect outside attackers and gather information. Spitzner, a founder of the Honeynet Project, argues they can also catch the most dangerous threat: the trusted **insider**, who is after your information rather than your systems.
- **Key concept, the honeytoken:** bait data, such as a fake customer record or a fake password in a document. Nobody should ever touch it, so any use of it is an alarm.
- **Why it matters for you:** this is where "any interaction with a decoy is suspicious by definition" comes from, the principle behind Lesson 1.

### 2. Thom, Shah & Sengupta (2021): *Correlation of Cyber Threat Intelligence Data Across Global Honeypots*
IEEE 11th Annual Computing and Communication Workshop and Conference (CCWC), pp. 766–772. [doi:10.1109/CCWC51732.2021.9376038](https://doi.org/10.1109/CCWC51732.2021.9376038)

- **Setup:** six **Cowrie** honeypots on cloud VMs in London, New York, Toronto, Amsterdam, Bangalore and Singapore, March to December 2020.
- **Results:** 170,865 unique source IPs, 6,527 of them seen at all six sites. Most post-login activity was **forwarding traffic through the honeypot** (direct-tcp), i.e. using hacked servers as tunnels and proxies. The same malicious filenames appeared everywhere: evidence of coordinated botnets.
- **Why it matters for you:** it's the same software as Lesson 9, and our dataset shows the same "Proxy / tunnel abuse" category. Placing sensors in several regions is the obvious upgrade if you ever go live.

### 3. Shamsi, Zhang, Kyoung & Liu (2022): *Measuring and Clustering Network Attackers using Medium-Interaction Honeypots*
IEEE European Symposium on Security and Privacy Workshops (EuroS&PW), pp. 294–306. [doi:10.1109/EuroSPW55150.2022.00036](https://doi.org/10.1109/EuroSPW55150.2022.00036)

- **Setup:** medium-interaction honeypots for five protocols (including SSH, HTTP and RDP) on AWS, with SSH sensors in three regions, for 22 months (2019–2021). Roughly 7 million sessions from 100,000+ IPs.
- **Method:** for each attacking IP they built features from **credentials tried, outbound requests, timing between probes and commands run**, clustered each feature, then combined the results (consensus clustering).
- **Results:** 48 groups of IPs that behave as one operator, including a distributed botnet running a single shared script. A small number of IPs produced most sessions, and most attackers stuck to one service.
- **Why it matters for you:** it explains why the dashboard charts passwords, commands and client software. Those are the fingerprints that link many IPs to one attacker. A good next step: cluster the dataset's `actor_id`s by their command sequences.

### 4. Otal & Canbaz (2024): *LLM Honeypot: Leveraging Large Language Models as Advanced Interactive Honeypot Systems*
IEEE Conference on Communications and Network Security (CNS). [doi:10.1109/CNS62487.2024.10735607](https://doi.org/10.1109/CNS62487.2024.10735607)

- **Idea:** a fake shell that's convincing enough keeps attackers busy for longer, so they reveal more. Instead of hand-written fake responses (like Cowrie's), use a language model.
- **Setup:** fine-tuned Llama 3 8B (with LoRA) on 617 Linux command examples, including commands from Cowrie logs. The model answers inside an SSH server built with **Paramiko**, the same library as our `ssh_honeypot.py`.
- **Results:** compared with Cowrie's real outputs, the fine-tuned model scored better than the base model on similarity metrics (e.g. cosine similarity 0.663 → 0.695).
- **Limitations to mention:** language models are slow and costly per command, and they can say things a real system wouldn't, which might give the honeypot away.

---

## How to talk about this in an interview
"My design follows the research: Spitzner's principle that any touch of a decoy is a signal; Cowrie as used by Thom et al.; the attacker fingerprints Shamsi et al. used for clustering; and the Paramiko approach Otal & Canbaz extended with an LLM, which is my planned next version."

**Try it:** pick one paper, read only the abstract and conclusion, and write three sentences: what they did, what they found, one limitation.

# Lesson 14: Writing a SOC threat report

`docs/report.html` is a one-page report in the format SOC (Security Operations Centre) analysts use. Print it to PDF (Ctrl+P) to bring to interviews.

## The structure, and why each part exists
| Section | Purpose |
|---|---|
| **TLP marking** | *Traffic Light Protocol* says who may see it. TLP:CLEAR = public. TLP:AMBER = your organisation and its clients only. |
| **Metadata** | Report ID, date, analyst, time period, confidence. Reports get cited later, so they need to be traceable. |
| **Bottom line up front (BLUF)** | Managers read only this. One finding, one action, in two sentences. |
| **Scope and sources** | What data, from where, over what period. Without this, nobody can judge your conclusions. |
| **Key findings** | 3 to 5 numbered findings, each with a number (Lesson 13). |
| **Observed TTPs** | ATT&CK table, so other teams can map it to their detections. |
| **Indicators (IOCs)** | Things defenders can search for: fingerprints, hashes, behaviours. |
| **Recommendations** | Prevent / detect / hunt / respond. Specific enough to act on today. |
| **Confidence and limitations** | What could make you wrong. Writing this builds trust. |

## Writing rules analysts follow
- **Short and specific:** "disable `PasswordAuthentication`", not "improve SSH security".
- **Separate fact from judgement:** "135 of 148 sessions share a HASSH" (fact) → "likely one operation" (assessment).
- **Use estimative language for judgements:** *likely*, *almost certainly*, *we assess with moderate confidence*.
- **Never overstate:** if the sample is biased, say so.

## Interview talking point
"I wrote a TLP:CLEAR threat report from 611 honeypot sessions. My key finding was that 91% of SSH backdoors came from one toolkit rotating through 126 IPs, so I recommended fingerprint-based detection over IP blocking."

**Try it:** write a 5-line BLUF email to a pretend manager about finding #2 (Telnet botnets).

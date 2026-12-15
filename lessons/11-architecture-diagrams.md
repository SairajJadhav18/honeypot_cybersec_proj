# Lesson 11: Drawing an architecture diagram

A diagram is often the first thing a recruiter or interviewer looks at. Ours is `docs/architecture.svg`, shown in the README and on the dashboard.

## What a good security architecture diagram shows
1. **Flow, left to right:** attacker → honeypot → logs → pipeline → dashboard. One direction, numbered steps.
2. **Trust boundaries:** the dashed red box is the Docker container. Boundaries show where untrusted input stops. Interviewers love asking "where are your trust boundaries?"
3. **Security controls written on the diagram:** "localhost only · non-root · read-only". Don't make people hunt for them.
4. **Data sensitivity:** the footnote says raw logs never leave the machine. Showing where sensitive data lives is a core idea in threat modelling.

## Why SVG?
SVG is text (XML), so it lives in Git, shows changes in diffs, scales to any size and renders on GitHub. Open `architecture.svg` in a text editor: each box is a `<rect>`, each label a `<text>`, each arrow a `<path>` with an arrowhead `marker`.

## Tools if you'd rather draw by hand
- **draw.io / diagrams.net** (free): export as SVG.
- **Excalidraw**: hand-drawn style, nice for LinkedIn posts.
- **Mermaid**: write the diagram as text, and GitHub renders it in Markdown:
```mermaid
flowchart LR
  A[Bot simulator] -->|logins| B[Honeypots in Docker]
  B --> C[JSON logs]
  D[Public dataset] --> E[Python pipeline]
  C --> E --> F[summary.json] --> G[D3 dashboard]
```

**Try it:** redraw the diagram yourself in draw.io from memory. If you can draw it, you can explain it in an interview.

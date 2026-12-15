# Small base image = fewer packages = less for an attacker to abuse.
FROM python:3.12-slim

# Run as an unprivileged user, never root. If someone ever found a bug in the
# honeypot, they would land in an account that can do almost nothing.
RUN useradd --create-home --uid 10001 honeypot
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py .
USER honeypot
ENV HONEYPOT_LOG=/logs/events.jsonl SSH_HOST_KEY=/logs/ssh_host_key
# High ports (above 1024) need no root privileges.
EXPOSE 2222 8080
CMD ["python", "-u", "main.py"]

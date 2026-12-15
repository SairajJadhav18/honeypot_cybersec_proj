# Lesson 3: The fake web admin login (`honeypot/web_honeypot.py`)

Bots crawl the web for admin pages such as `/admin`, `/wp-login.php` (WordPress) and `/phpmyadmin`, then try default passwords. Routers and cameras are favourite targets because many still use `admin/admin`.

## How our code works
- Built on Python's **standard library** `http.server`. Fewer dependencies = less code that could have its own vulnerabilities. This is the idea of a **small attack surface**.
- **Every path** returns the same "Router Admin" login page, so whatever a scanner probes for, it finds something.
- `do_POST` reads the submitted username and password, **logs** them, and always answers "Invalid username or password".
- It pretends to be `Apache/2.4.41 (Ubuntu)` in the `Server` header, again to look ordinary.

## Defensive habits shown in the code
- `MAX_BODY = 4096`: never read unlimited data from a stranger. Otherwise someone could send a 10 GB request and crash us (a **denial of service**).
- Every logged value is truncated (`[:300]`) for the same reason.
- `html.escape(...)` whenever text is put into HTML. If you ever echo user input back without escaping, you create **XSS (cross-site scripting)**, one of the most common web bugs. Good habit even when it isn't strictly needed.

**Try it:** open http://127.0.0.1:8080/wp-login.php in your browser, log in with anything, then look at the log. Note how the `path` and `user_agent` fields show what the "attacker" was looking for and which tool they used.

"""Play the attacker against YOUR OWN local honeypot, to test it.

It behaves like the brute-force bots seen in the real dataset: it tries a list
of default usernames and passwords over SSH and against the web login.

SAFETY: it refuses to target anything except this computer (127.0.0.1).
Running password-guessing tools against systems you don't own is illegal in
most countries, even "just to test". Only ever attack your own lab.

Lesson: lessons/05-test-your-honeypot.md
Usage:  python pipeline/attack_simulator.py
"""
import random
import socket
import time
import urllib.parse
import urllib.request

import paramiko

TARGET = "127.0.0.1"
SSH_PORT, HTTP_PORT = 2222, 8080

# Classic default credentials. Bots try these because so many devices ship with them.
CREDS = [("root", "root"), ("root", "123456"), ("admin", "admin"), ("root", "password"),
         ("ubuntu", "ubuntu"), ("pi", "raspberry"), ("admin", "1234"), ("user", "user"),
         ("root", "toor"), ("oracle", "oracle"), ("test", "test"), ("root", "admin123"),
         ("support", "support"), ("guest", "guest"), ("ftpuser", "ftpuser"), ("root", "12345678")]
PATHS = ["/", "/admin", "/wp-login.php", "/phpmyadmin/", "/.env", "/login"]


def ssh_try(user, pw):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(TARGET, SSH_PORT, username=user, password=pw, timeout=5,
                       allow_agent=False, look_for_keys=False)
        print(f"  ssh  {user}:{pw}  -> ACCEPTED (this should never happen!)")
    except paramiko.AuthenticationException:
        print(f"  ssh  {user}:{pw}  -> rejected, and logged")
    except (OSError, paramiko.SSHException) as e:
        print(f"  ssh  could not connect: {e}. Is the honeypot running?")
    finally:
        client.close()


def http_try(user, pw):
    for path in random.sample(PATHS, 2):  # bots probe for admin pages first
        urllib.request.urlopen(f"http://{TARGET}:{HTTP_PORT}{path}", timeout=5).read()
    data = urllib.parse.urlencode({"username": user, "password": pw}).encode()
    req = urllib.request.Request(f"http://{TARGET}:{HTTP_PORT}/login", data=data,
                                 headers={"User-Agent": "Mozilla/5.0 (compatible; lab-bot/1.0)"})
    urllib.request.urlopen(req, timeout=5).read()
    print(f"  http {user}:{pw}  -> rejected, and logged")


if __name__ == "__main__":
    assert socket.gethostbyname(TARGET) == "127.0.0.1", "only attack your own machine"
    print(f"Simulating a brute-force bot against {TARGET} ...")
    for user, pw in CREDS:
        ssh_try(user, pw)
        try:
            http_try(user, pw)
        except OSError as e:
            print(f"  http could not connect: {e}")
        time.sleep(0.2)
    print("Done. Now run: python pipeline/build_dashboard_data.py")

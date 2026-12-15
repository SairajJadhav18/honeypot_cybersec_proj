"""A low-interaction SSH honeypot.

It speaks real SSH (thanks to the paramiko library), so scanners and brute-force
bots treat it like a genuine server. Every username/password they try is logged,
and every attempt is rejected. Nothing an attacker sends is ever executed.

Lesson: lessons/02-ssh-honeypot.md
"""
import os
import socket
import threading

import paramiko

from event_log import log_event

HOST = "0.0.0.0"          # inside the container; docker-compose only exposes it to localhost
PORT = int(os.environ.get("SSH_PORT", "2222"))
KEY_PATH = os.environ.get("SSH_HOST_KEY", "logs/ssh_host_key")
# The banner is what a client sees first. Pretending to be a common, slightly old
# Ubuntu OpenSSH makes the honeypot look like a normal, lazily-patched server.
BANNER = "SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.5"


def load_host_key() -> paramiko.RSAKey:
    """A real SSH server has a stable host key; generating a new one each start
    would be a giveaway that this is a honeypot."""
    if os.path.exists(KEY_PATH):
        return paramiko.RSAKey(filename=KEY_PATH)
    key = paramiko.RSAKey.generate(2048)
    os.makedirs(os.path.dirname(KEY_PATH) or ".", exist_ok=True)
    key.write_private_key_file(KEY_PATH)
    return key


class FakeServer(paramiko.ServerInterface):
    """paramiko calls these methods during the SSH handshake. We answer like a
    real server would, but never let anyone in."""

    def __init__(self, src_ip: str):
        self.src_ip = src_ip

    def get_allowed_auths(self, username):
        return "password"  # only offer password login: that's what bots attack

    def check_auth_password(self, username, password):
        log_event("ssh", self.src_ip, "login_attempt",
                  username=username, password=password, success=False)
        return paramiko.AUTH_FAILED

    def check_auth_publickey(self, username, key):
        log_event("ssh", self.src_ip, "login_attempt", username=username,
                  key_type=key.get_name(), fingerprint=key.fingerprint, success=False)
        return paramiko.AUTH_FAILED

    def check_channel_request(self, kind, chanid):
        # Nobody ever authenticates, so no shell or command channel is ever opened.
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED


def handle(client: socket.socket, addr, host_key):
    src_ip = addr[0]
    log_event("ssh", src_ip, "connect", src_port=addr[1])
    transport = paramiko.Transport(client)
    transport.local_version = BANNER
    transport.add_server_key(host_key)
    try:
        transport.start_server(server=FakeServer(src_ip))
        log_event("ssh", src_ip, "client_version", client=transport.remote_version)
        # Wait until the bot gives up (or 60 s), so it can try several passwords.
        transport.join(60)
    except (paramiko.SSHException, EOFError, ConnectionResetError, OSError) as e:
        log_event("ssh", src_ip, "error", detail=type(e).__name__)
    finally:
        transport.close()


def main():
    host_key = load_host_key()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(100)
    print(f"[ssh] fake SSH server listening on port {PORT}", flush=True)
    while True:
        client, addr = server.accept()
        # one thread per connection, so a slow bot can't block everyone else
        threading.Thread(target=handle, args=(client, addr, host_key), daemon=True).start()


if __name__ == "__main__":
    main()

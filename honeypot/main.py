"""Start both fake services in one process."""
import threading

import ssh_honeypot
import web_honeypot

if __name__ == "__main__":
    threading.Thread(target=web_honeypot.main, daemon=True).start()
    ssh_honeypot.main()

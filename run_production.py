import os
import sys
import socket
import subprocess
import base64
from dotenv import load_dotenv
from waitress import serve

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

from app import create_app, create_db_and_seed

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # 8.8.8.8 is Google DNS, connection is not actually established but used to resolve local interface IP
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"

def find_free_port(start_port=8080):
    port = start_port
    while port < 65535:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                # bind to all interfaces to test if port is free
                s.bind(('0.0.0.0', port))
                return port
            except OSError:
                port += 1
    raise RuntimeError("No free ports found.")

def offer_windows_firewall_rule(port):
    if os.name != "nt" or not sys.stdin.isatty():
        return

    rule_name = f"ICH Ticketing TCP {port} Private LAN"
    answer = input(
        f"Create or update a Windows Firewall rule for TCP port {port} "
        "on Private networks only? [y/N]: "
    )
    if answer.strip().lower() not in {"y", "yes"}:
        print("[INFO] Skipping the Windows Firewall rule.")
        return

    escaped_rule_name = rule_name.replace("'", "''")
    firewall_script = (
        "$ErrorActionPreference = 'Stop'; "
        f"$ruleName = '{escaped_rule_name}'; "
        "Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue "
        "| Remove-NetFirewallRule; "
        f"New-NetFirewallRule -DisplayName $ruleName -Direction Inbound "
        f"-Action Allow -Protocol TCP -LocalPort {port} "
        "-Profile Private -RemoteAddress LocalSubnet | Out-Null"
    )
    encoded_script = base64.b64encode(
        firewall_script.encode("utf-16le")
    ).decode("ascii")
    elevation_script = (
        "$ErrorActionPreference = 'Stop'; "
        "try { "
        f"$process = Start-Process -FilePath 'powershell.exe' -Verb RunAs "
        f"-Wait -PassThru -ArgumentList '-NoProfile -EncodedCommand {encoded_script}'; "
        "exit $process.ExitCode "
        "} catch { Write-Error $_; exit 1 }"
    )

    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", elevation_script],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        print(f"[INFO] Windows Firewall rule enabled for TCP port {port}.")
    else:
        details = (result.stderr or result.stdout).strip()
        print("[WARN] Could not add the Windows Firewall rule.")
        if details:
            print(details)

def run_migrations():
    print("------------------------------------------------------------")
    print("[ICH] ICH-Ticketing: Running database migrations/checks...")
    print("------------------------------------------------------------")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "flask",
            "--app",
            "app",
            "db",
            "upgrade",
        ],
        cwd=BASE_DIR,
        check=True,
    )
    print("Database migrations are up-to-date.")

    create_db_and_seed()
    print("Database initialization complete.")
    print("------------------------------------------------------------\n")

def main():
    # Initialize flask application
    app = create_app()

    # Run DB upgrade/checks and seed initial data if needed
    run_migrations()

    # Determine port
    default_port = int(os.environ.get("PORT", 8080))
    try:
        port = find_free_port(default_port)
    except Exception as e:
        print(f"Error finding a free port: {e}")
        sys.exit(1)

    offer_windows_firewall_rule(port)

    local_ip = get_local_ip()

    banner = f"""
============================================================
  ICH-TICKETING MANAGEMENT SYSTEM - PRODUCTION SERVER
============================================================
Status:          RUNNING (via Waitress WSGI)
Local Access:    http://localhost:{port}
Network Access:  http://{local_ip}:{port}
============================================================
[INFO] Other devices on the same local network can access the
       system using the "Network Access" URL shown above.

-> Press Ctrl+C to shut down the server.
============================================================
"""
    print(banner)

    try:
        serve(app, host='0.0.0.0', port=port, threads=4)
    except KeyboardInterrupt:
        print("\nStopping ICH-Ticketing server. Goodbye!")

if __name__ == '__main__':
    main()

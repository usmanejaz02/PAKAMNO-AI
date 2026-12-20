"""Windows desktop launcher for PAKAMNO AI.
Starts the local Streamlit app and opens it in a desktop window.
"""
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = 8501
URL = f"http://{HOST}:{PORT}"

def port_is_open(host, port):
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False

def wait_for_server(process, seconds=35):
    end = time.time() + seconds
    while time.time() < end:
        if process.poll() is not None:
            raise RuntimeError(
                "PAKAMNO AI server stopped. Check that dependencies are installed."
            )
        if port_is_open(HOST, PORT):
            return True
        time.sleep(0.4)
    raise TimeoutError("PAKAMNO AI did not start in time.")

def main():
    command = [
        sys.executable, "-m", "streamlit", "run", str(ROOT / "app.py"),
        "--server.address", HOST,
        "--server.port", str(PORT),
        "--server.headless", "true",
        "--browser.gatherUsageStats", "false",
    ]
    server = subprocess.Popen(
        command, cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    try:
        wait_for_server(server)
        try:
            import webview
            webview.create_window(
                "PAKAMNO AI",
                URL,
                width=1280,
                height=820,
                min_size=(900, 600),
                background_color="#090714",
            )
            webview.start()
        except ImportError:
            print("pywebview is not installed. Opening PAKAMNO AI in your browser.")
            webbrowser.open(URL)
            input("Press Enter here to close PAKAMNO AI... ")
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nPAKAMNO AI could not start: {exc}")
        input("Press Enter to exit...")

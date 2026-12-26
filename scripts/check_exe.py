"""Try a built HookDNA.exe with no Python on the path: python scripts/check_exe.py dist/HookDNA.exe"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

exe = str(Path(sys.argv[1]).resolve())
env = {k: v for k, v in os.environ.items() if k.upper() != "PATH" and not k.upper().startswith("PYTHON")}
env.update(PATH=r"C:\Windows\System32", HOOKDNA_HOME=tempfile.mkdtemp())

hello = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}}}) + "\n"
said = subprocess.run([exe, "mcp"], input=hello.encode(), env=env, capture_output=True, timeout=60).stdout
assert json.loads(said)["result"]["serverInfo"]["name"] == "hookdna", said

p = subprocess.Popen([exe, "--port", "18765", "--no-open"], env=env)
try:
    for _ in range(300):
        try:
            got = json.load(urllib.request.urlopen("http://127.0.0.1:18765/api/all", timeout=5))
            break
        except OSError:
            time.sleep(.1)
    else:
        sys.exit("It did not start.")
    page = urllib.request.urlopen("http://127.0.0.1:18765/", timeout=5).read()
    assert len(got["packs"]) >= 12 and b"HookDNA" in page and got["claude"] == [exe, "mcp"]
finally:
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
print("HookDNA.exe", got["version"], "works without Python.")

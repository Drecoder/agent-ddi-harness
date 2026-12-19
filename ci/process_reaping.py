"""F-0115: the pinned CI container must reap orphaned test descendants."""

import subprocess
import sys
import time
from pathlib import Path


# A test process can exit while a child it launched is still alive. The container's init
# must adopt and reap that child; otherwise repeated mutant runs exhaust the PID limit.
child = (
    "import subprocess, sys; "
    "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(0.1)'], "
    "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); print(p.pid)"
)
pid = int(subprocess.check_output([sys.executable, "-c", child], text=True))
process = Path(f"/proc/{pid}")
deadline = time.monotonic() + 2
while process.exists() and time.monotonic() < deadline:
    time.sleep(0.025)
if process.exists():
    raise SystemExit(f"F-0115: orphaned test descendant {pid} was not reaped")
print("F-0115: orphaned test descendant was reaped")

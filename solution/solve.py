import json
import re
from collections import Counter
from pathlib import Path

LOG_PATH = Path("/app/access.log")
OUT_PATH = Path("/app/report.json")

LINE_RE = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\[[^\]]+\]\s+'
    r'"(?P<method>[A-Z]+)\s+(?P<path>\S+)\s+HTTP/[0-9.]+"\s+'
    r'(?P<status>\d{3})\s+\S+$'
)

ips = set()
method_counts = Counter()
status_counts = Counter()
path_counts = Counter()
total_requests = 0

with LOG_PATH.open("r", encoding="utf-8") as log_file:
    for line_number, raw_line in enumerate(log_file, start=1):
        line = raw_line.strip()
        if not line:
            continue

        match = LINE_RE.match(line)
        if match is None:
            raise ValueError(f"Malformed log line {line_number}: {raw_line.rstrip()}")

        total_requests += 1
        ip = match.group("ip")
        method = match.group("method")
        path = match.group("path")
        status = match.group("status")

        ips.add(ip)
        method_counts[method] += 1
        path_counts[path] += 1
        status_counts[status] += 1

if path_counts:
    top_path = sorted(path_counts.items(), key=lambda item: (-item[1], item[0]))[0][0]
else:
    top_path = None

report = {
    "total_requests": total_requests,
    "unique_ips": len(ips),
    "client_ips": sorted(ips),
    "method_counts": dict(sorted(method_counts.items())),
    "status_counts": dict(sorted(status_counts.items())),
    "path_counts": dict(sorted(path_counts.items())),
    "top_path": top_path,
}

OUT_PATH.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

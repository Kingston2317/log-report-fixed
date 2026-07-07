import json
import sys
import time
import traceback
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
CTRF_PATH = Path("/logs/verifier/ctrf.json")

EXPECTED_REPORT = {
    "total_requests": 6,
    "unique_ips": 3,
    "client_ips": ["10.0.0.5", "192.168.0.1", "192.168.0.2"],
    "method_counts": {"GET": 5, "POST": 1},
    "status_counts": {"200": 5, "401": 1},
    "path_counts": {"/about.html": 2, "/api/login": 1, "/index.html": 3},
    "top_path": "/index.html",
}


def load_report():
    with REPORT_PATH.open("r", encoding="utf-8") as report_file:
        return json.load(report_file)


def assert_report_exists():
    assert REPORT_PATH.exists(), "/app/report.json was not created"
    assert REPORT_PATH.is_file(), "/app/report.json is not a regular file"


def assert_report_is_valid_json_object():
    report = load_report()
    assert isinstance(report, dict), "report.json must contain a JSON object"


def assert_report_matches_expected_content():
    report = load_report()
    assert set(report.keys()) == set(EXPECTED_REPORT.keys()), (
        f"top-level keys differ: expected {sorted(EXPECTED_REPORT.keys())}, "
        f"got {sorted(report.keys())}"
    )
    assert report == EXPECTED_REPORT, (
        "report.json content did not match the expected access-log summary; "
        f"expected {EXPECTED_REPORT!r}, got {report!r}"
    )


def run_test(name, func):
    start = time.time()
    try:
        func()
    except Exception as exc:  # AssertionError included; keep verifier robust.
        return {
            "name": name,
            "status": "failed",
            "duration": round(time.time() - start, 6),
            "message": str(exc),
            "trace": traceback.format_exc(),
        }
    return {
        "name": name,
        "status": "passed",
        "duration": round(time.time() - start, 6),
    }


def main():
    checks = [
        ("report file exists", assert_report_exists),
        ("report is valid JSON object", assert_report_is_valid_json_object),
        ("report content is exact", assert_report_matches_expected_content),
    ]

    tests = [run_test(name, func) for name, func in checks]
    passed = sum(1 for test in tests if test["status"] == "passed")
    failed = len(tests) - passed

    ctrf = {
        "results": {
            "tool": {"name": "custom-python-verifier"},
            "summary": {
                "tests": len(tests),
                "passed": passed,
                "failed": failed,
                "pending": 0,
                "skipped": 0,
                "other": 0,
            },
            "tests": tests,
        }
    }
    CTRF_PATH.parent.mkdir(parents=True, exist_ok=True)
    CTRF_PATH.write_text(json.dumps(ctrf, indent=2) + "\n", encoding="utf-8")

    for test in tests:
        status = "PASS" if test["status"] == "passed" else "FAIL"
        print(f"{status}: {test['name']}")
        if test["status"] == "failed":
            print(f"  {test['message']}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

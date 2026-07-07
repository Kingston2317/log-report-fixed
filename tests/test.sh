#!/usr/bin/env bash
set -u

mkdir -p /logs/verifier

python3 /tests/test_outputs.py
status=$?

if [ "$status" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

if [ ! -f /logs/verifier/ctrf.json ]; then
  cat > /logs/verifier/ctrf.json <<'JSON'
{"results":{"tool":{"name":"custom-python-verifier"},"summary":{"tests":1,"passed":0,"failed":1,"pending":0,"skipped":0,"other":0},"tests":[{"name":"verifier execution","status":"failed","message":"test_outputs.py did not produce ctrf.json"}]}}
JSON
fi

exit 0

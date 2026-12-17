#!/usr/bin/env bash
set -euo pipefail
for port in 8001 8002 8003 8004 8005 8006 8007 8008 8009 8010 8011 8012 8080; do
  printf "Checking localhost:%s ... " "$port"
  curl -fsS "http://localhost:$port/health" >/dev/null && echo OK || echo FAILED
done

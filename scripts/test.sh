#!/usr/bin/env bash
set -euo pipefail #stop at the first error
cd "$(dirname "$0")/.." #go to the root of the repo
pytest -q #run local tests without yahoo

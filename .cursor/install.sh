#!/usr/bin/env bash
#
# Idempotent environment bootstrap for the Intelligent Paper Pipeline.
#
# Safe to run repeatedly: it installs the system packages needed to build a
# Python virtual environment, (re)creates the venv only when missing, and
# refreshes Python dependencies from requirements.txt.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "==> Installing system dependencies"
export DEBIAN_FRONTEND=noninteractive
sudo apt-get update -qq
# python3-venv / build tools are required to create the venv and build wheels
# that ship only as source distributions. poppler-utils backs pdf2image.
sudo apt-get install -y --no-install-recommends \
  python3-venv \
  python3-pip \
  build-essential \
  libffi-dev \
  libssl-dev \
  poppler-utils

echo "==> Creating Python virtual environment (if missing)"
if [ ! -x "venv/bin/python" ]; then
  python3 -m venv venv
fi

# shellcheck disable=SC1091
source venv/bin/activate

echo "==> Upgrading pip"
python -m pip install --upgrade pip

echo "==> Installing Python dependencies"
pip install -r requirements.txt

echo "==> Ensuring runtime directories exist"
mkdir -p data temp uploads output templates

echo "==> Environment setup complete"
python --version

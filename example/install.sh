#!/bin/bash
set -euo pipefail

# Default values (optional: SSH_CONFIG falls back to ~/.ssh/config)
SSH_CONFIG="${HOME}/.ssh/config"
EC2_ALIAS=""
REMOTE_DIR=""
TEMP_DIR="/tmp/polaris"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Project root directory (polaris/)
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Files to copy
MAIN_PY="${SCRIPT_DIR}/main.py"
WHL_FILES=("${ROOT_DIR}"/dist/*.whl)

usage() {
  echo "Usage: $0 --node <ec2_alias> --dir <remote_dir> [--config <path/to/ssh_config>]"
  exit 1
}

# Parse arguments
while [[ $# -gt 0 ]]; do
  case "$1" in
    -c|--config)
      SSH_CONFIG="$2"
      shift 2
      ;;
    -n|--node)
      EC2_ALIAS="$2"
      shift 2
      ;;
    -d|--dir)
      REMOTE_DIR="$2"
      shift 2
      ;;
    -h|--help)
      usage
      ;;
    *)
      echo "Error: Unknown option '$1'"
      usage
      ;;
  esac
done

# Validate required arguments
if [ -z "$EC2_ALIAS" ] || [ -z "$REMOTE_DIR" ]; then
  echo "Error: --node and --dir are required."
  usage
fi

# Validate SSH config file exists
if [ ! -f "$SSH_CONFIG" ]; then
  echo "Error: SSH config file not found at '$SSH_CONFIG'"
  exit 1
fi

if [ ! -f "$MAIN_PY" ]; then
  echo "Error: main.py not found at '$MAIN_PY'"
  exit 1
fi

if [ ! -f "${WHL_FILES[0]}" ]; then
  echo "Error: No .whl file found in '${ROOT_DIR}/dist/'"
  exit 1
fi

echo "Project root: $ROOT_DIR"
echo "Using SSH config: $SSH_CONFIG"

# Ensure remote directory exists before copying
if ! ssh -F "$SSH_CONFIG" "$EC2_ALIAS" "mkdir -p '$TEMP_DIR'"; then
  echo "Error: Failed to create or access remote directory '$TEMP_DIR'."
  exit 1
fi

echo "Using SSH config: $SSH_CONFIG"

# Copy the .whl file(s) and main.py to EC2
echo "Copying files to ${EC2_ALIAS}:${TEMP_DIR}/"
scp -F "$SSH_CONFIG" \
  "${WHL_FILES[@]}" \
  "$MAIN_PY" \
  "${EC2_ALIAS}:${TEMP_DIR}/"

echo "Running inline script on '${EC2_ALIAS}'..."
if ! ssh -F "$SSH_CONFIG" "$EC2_ALIAS" "bash -s -- '$REMOTE_DIR' '$TEMP_DIR'" << 'EOF'
  set -e
  REMOTE_DIR="$1"
  TEMP_DIR="$2"
  MAIN_PY="${TEMP_DIR}/main.py"
  WHL_FILES=("${TEMP_DIR}"/*.whl)

  # Export variables so the inner bash shell launched by salloc can see them
  export REMOTE_DIR MAIN_PY

  salloc -N 3 bash -c '
    set -e
    srun --ntasks-per-node=1 mkdir -p "$REMOTE_DIR"
    # Broadcast main.py
    sbcast -f -p "$MAIN_PY" "${REMOTE_DIR}/main.py"

    # Broadcast each .whl file
    for whl in "$@"; do
      dest="${REMOTE_DIR}/$(basename "$whl")"
      sbcast -f -p "$whl" "${REMOTE_DIR}/$(basename "$whl")"
      srun --ntasks-per-node=1 python3.13 -m pip install --force-reinstall "$dest"
    done
    srun --ntasks-per-node=1 rm -rf "$TEMP_DIR"
  exit
  ' _ "${WHL_FILES[@]}"
EOF
then
  echo "Error: Remote inline script failed."
  exit 1
fi
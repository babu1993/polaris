#!/bin/bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <script.py> [--name NAME] [--job_id ID] [--num_nodes N] [--tasks_per_node T] [extra args...]" >&2
  exit 1
fi

SCRIPT="$(realpath "$1")"
shift

POLARIS_JOB_NAME=""
POLARIS_JOB_ID=""
POLARIS_NUM_NODES="${POLARIS_NUM_NODES:-}"
TASKS_PER_NODE="${TASKS_PER_NODE:-}"
POLARIS_NODE_ID="${SLURM_NODEID:-0}"
EXTRA_ARGS=()

# Parse arguments, keeping any remaining args for Python
while [[ $# -gt 0 ]]; do
  case "$1" in
    --name)
      [[ $# -lt 2 ]] && { echo "Error: --name requires a value." >&2; exit 1; }
      POLARIS_JOB_NAME="$2"
      shift 2
      ;;
    --job_id)
      [[ $# -lt 2 ]] && { echo "Error: --job_id requires a value." >&2; exit 1; }
      POLARIS_JOB_ID="$2"
      shift 2
      ;;
    --num_nodes)
      [[ $# -lt 2 ]] && { echo "Error: --num_nodes requires a value." >&2; exit 1; }
      POLARIS_NUM_NODES="$2"
      shift 2
      ;;
    --tasks_per_node)
      [[ $# -lt 2 ]] && { echo "Error: --tasks_per_node requires a value." >&2; exit 1; }
      TASKS_PER_NODE="$2"
      shift 2
      ;;
    *)
      EXTRA_ARGS+=("$1")
      shift
      ;;
  esac
done

# Error out if neither CLI argument nor environment variable was provided
if [[ -z "$POLARIS_NUM_NODES" ]]; then
  echo "Error: POLARIS_NUM_NODES must be set via --num_nodes argument or POLARIS_NUM_NODES environment variable." >&2
  exit 1
fi

if [[ -z "$TASKS_PER_NODE" ]]; then
  echo "Error: TASKS_PER_NODE must be set via --tasks_per_node argument or TASKS_PER_NODE environment variable." >&2
  exit 1
fi

TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
MASTER_LOG="server_master_${POLARIS_JOB_NAME}_${POLARIS_JOB_ID}_${TIMESTAMP}.log"

export POLARIS_MASTER_IP=$(hostname -I | awk '{print $1}')
export POLARIS_HOST_IP="$POLARIS_MASTER_IP"
export POLARIS_JOB_NAME
export POLARIS_JOB_ID
export POLARIS_NUM_NODES
export POLARIS_NODE_ID

SERVER_PID=""
WORKER_PID=""

cleanup() {
  if [[ -n "$WORKER_PID" ]] && kill -0 "$WORKER_PID" 2>/dev/null; then
    kill "$WORKER_PID" 2>/dev/null || true
  fi
  if [[ -n "$SERVER_PID" ]] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

# Start master in background with IS_POLARIS_MASTER set inline only for this process
IS_POLARIS_MASTER="true" python3.13 -u "$SCRIPT" ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} > "$MASTER_LOG" 2>&1 &
SERVER_PID=$!
echo "Master started in background with PID: $SERVER_PID (logging to $MASTER_LOG)"

MASTER_PORT=""
for i in {1..30}; do
  if ! kill -0 "$SERVER_PID" 2>/dev/null; then
    echo "Error: Master process $SERVER_PID exited unexpectedly. Check $MASTER_LOG" >&2
    exit 1
  fi
  MASTER_PORT=$(ss -ltnp 2>/dev/null | awk -v pat="pid=${SERVER_PID}[,)]" '$0 ~ pat {print $4}' | awk -F: '{print $NF}' | head -n1 || true)
  if [[ -n "$MASTER_PORT" ]]; then
    break
  fi
  sleep 1
done

if [[ -z "$MASTER_PORT" ]]; then
  echo "Error: Could not detect listening port for PID $SERVER_PID" >&2
  exit 1
fi

export POLARIS_MASTER_PORT="$MASTER_PORT"
export POLARIS_MASTER_ENDPOINT="${POLARIS_MASTER_IP}:${POLARIS_MASTER_PORT}"
echo "Detected master port: $POLARIS_MASTER_PORT"
echo "Detected master endpoint: $POLARIS_MASTER_ENDPOINT"

# Start worker(s) via srun inside bash
WORKER_LOG="server_worker_${POLARIS_JOB_NAME}_${POLARIS_JOB_ID}_${TIMESTAMP}_%t.log"
srun --nodes="$POLARIS_NUM_NODES" --ntasks-per-node="$TASKS_PER_NODE" \
     --export=ALL \
     --output="$WORKER_LOG" --error="$WORKER_LOG" \
     bash -c '
       read -r POLARIS_HOST_IP _ <<< "$(hostname -I)"
       export POLARIS_HOST_IP
       export POLARIS_NODE_ID="${SLURM_NODEID:-0}"
       export IS_POLARIS_MASTER="false"
       python3.13 -u "$1" "${@:2}"
     ' _ "$SCRIPT" ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} &
WORKER_PID=$!
echo "Worker(s) launched via srun with PID: $WORKER_PID"

wait "$WORKER_PID"
# Wait for master to finish, then clean up workers
wait "$SERVER_PID"
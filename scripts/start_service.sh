#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

echo "============================================================"
echo "  CDT-AutoCAD: On-Demand Service Launcher (PC 171)"
echo "============================================================"

# Locate Python
PYTHON_BIN=""
if [ -f "${REPO_ROOT}/.venv/Scripts/python.exe" ]; then
    PYTHON_BIN="${REPO_ROOT}/.venv/Scripts/python.exe"
elif [ -f "${REPO_ROOT}/.venv/bin/python" ]; then
    PYTHON_BIN="${REPO_ROOT}/.venv/bin/python"
elif [ -f "${REPO_ROOT}/venv/Scripts/python.exe" ]; then
    PYTHON_BIN="${REPO_ROOT}/venv/Scripts/python.exe"
elif command -v python3 &>/dev/null; then
    PYTHON_BIN="python3"
elif command -v python &>/dev/null; then
    PYTHON_BIN="python"
else
    echo "[ERROR] Python not found. Please setup .venv."
    exit 1
fi

PORT="${1:-8811}"
TRANSPORT="${2:-streamable-http}"

export CDT_AUTOCAD_BACKEND="${CDT_AUTOCAD_BACKEND:-com}"
export CDT_AUTOCAD_COM_PROGID="${CDT_AUTOCAD_COM_PROGID:-AutoCAD.Application.26}"
export CDT_AUTOCAD_COM_ATTACH_POLICY="${CDT_AUTOCAD_COM_ATTACH_POLICY:-attach_only}"
export CDT_AUTOCAD_ALLOWED_PATHS="${CDT_AUTOCAD_ALLOWED_PATHS:-${REPO_ROOT}}"

echo "[INFO] Python:    ${PYTHON_BIN}"
echo "[INFO] Backend:   ${CDT_AUTOCAD_BACKEND} (${CDT_AUTOCAD_COM_PROGID})"
echo "[INFO] Transport: ${TRANSPORT}"
echo "[INFO] Port:      ${PORT}"
echo "------------------------------------------------------------"
echo "Starting CDT-AutoCAD service on PC 171..."

if [ "${TRANSPORT}" = "stdio" ]; then
    exec "${PYTHON_BIN}" -m cdt_autocad.server --transport stdio
else
    exec "${PYTHON_BIN}" -m cdt_autocad.server --transport "${TRANSPORT}" --host 127.0.0.1 --port "${PORT}"
fi

#!/bin/bash
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$PROJECT_DIR/.pids"

if [ ! -f "$PID_FILE" ]; then
    echo "실행 중인 프로세스가 없습니다."
    exit 0
fi

read -r BACKEND_PID FRONTEND_PID < "$PID_FILE"

kill "$BACKEND_PID" 2>/dev/null && echo "백엔드 종료 (PID: $BACKEND_PID)"
kill "$FRONTEND_PID" 2>/dev/null && echo "프론트엔드 종료 (PID: $FRONTEND_PID)"

rm "$PID_FILE"
echo "모두 종료되었습니다."

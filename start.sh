#!/bin/bash
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOG_DIR="$PROJECT_DIR/logs"
mkdir -p "$LOG_DIR"

# 이미 실행 중인지 확인
if [ -f "$PROJECT_DIR/.pids" ]; then
    echo "이미 실행 중입니다. 먼저 ./stop.sh 를 실행하세요."
    exit 1
fi

# 백엔드 의존성 설치 및 실행
cd "$PROJECT_DIR/backend"
echo "백엔드 의존성 설치 중..."
pip install -r requirements.txt -q
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > "$LOG_DIR/backend.log" 2>&1 &
BACKEND_PID=$!

# 프론트엔드 의존성 설치 및 실행
cd "$PROJECT_DIR/frontend"
echo "프론트엔드 의존성 설치 중..."
npm install --silent
nohup npm run dev > "$LOG_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!

# PID 저장
echo "$BACKEND_PID $FRONTEND_PID" > "$PROJECT_DIR/.pids"

echo "실행 완료!"
echo "  백엔드:    http://localhost:8000  (PID: $BACKEND_PID)"
echo "  프론트엔드: http://localhost:3000  (PID: $FRONTEND_PID)"
echo "  로그:      $LOG_DIR/"
echo ""
echo "종료하려면: ./stop.sh"

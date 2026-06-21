#!/bin/bash
echo "========================================"
echo "  股票策略回测可视化平台"
echo "========================================"
echo ""

echo "正在启动 Flask 后端服务..."
python app.py &
FLASK_PID=$!

echo "等待后端服务启动..."
sleep 3

echo "正在启动前端开发服务器..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo "  服务启动完成！"
echo "  前端地址: http://localhost:5173"
echo "  后端地址: http://localhost:5000"
echo "========================================"
echo ""

cleanup() {
    echo ""
    echo "正在停止服务..."
    kill $FLASK_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "服务已停止"
    exit 0
}

trap cleanup SIGINT SIGTERM

wait

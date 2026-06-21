@echo off
echo ========================================
echo   股票策略回测可视化平台
echo ========================================
echo.

echo 正在启动 Flask 后端服务...
start "Flask Backend" python app.py

echo 等待后端服务启动...
timeout /t 3 /nobreak > nul

echo 正在启动前端开发服务器...
cd frontend
start "Frontend Dev Server" npm run dev
cd ..

echo.
echo ========================================
echo   服务启动完成！
echo   前端地址: http://localhost:5173
echo   后端地址: http://localhost:5000
echo ========================================
echo.
echo 按任意键退出...
pause > nul

@echo off
echo ========================================
echo 全国心理健康宏观治理决策支持平台
echo ========================================
echo.

cd /d "%~dp0"

echo 正在检查依赖包...
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo 安装依赖包，请稍候...
    pip install streamlit pandas numpy plotly statsmodels -q
)

echo.
echo ========================================
echo 平台启动中，请稍候...
echo 访问地址: http://localhost:8501
echo 按 Ctrl+C 可停止服务
echo ========================================
echo.

streamlit run app.py --server.port 8501
pause

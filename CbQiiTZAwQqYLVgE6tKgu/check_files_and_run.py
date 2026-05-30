import os
import subprocess
import sys
print("📂 检查项目文件...")
print("="*60)
# 列出所有文件
files = [
    'requirements.txt',
    'generate_data.py',
    'app.py',
    'macro_trend_monitoring.py',
    'risk_warning.py',
    'resource_matching.py',
    'governance_strategy.py',
    'factor_analysis.py',
    'digital_service.py'
]
all_ok = True
for f in files:
    if os.path.exists(f):
        size = os.path.getsize(f)
        print(f"✅ {f} ({size} 字节)")
    else:
        print(f"❌ {f} 不存在！")
        all_ok = False
print(f"\n📁 工作目录: {os.getcwd()}")
print()
if not all_ok:
    print("❌ 部分文件缺失，请检查！")
    utils.set_state(success=False)
else:
    print("✅ 所有文件完整！")
    print()
    print("📦 步骤1：安装依赖包...")
    result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt', '-q'],
                          capture_output=True, text=True)
    if result.returncode == 0:
        print("✅ 依赖安装完成！")
    else:
        print(f"⚠️ 依赖安装可能有警告，继续尝试...")
    print()
    print("📊 步骤2：生成模拟数据...")
    result = subprocess.run([sys.executable, 'generate_data.py'],
                          capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(f"❌ 数据生成失败: {result.stderr}")
        utils.set_state(success=False)
    else:
        print("✅ 数据生成成功！")
        print()
        print("🚀 步骤3：启动Streamlit平台...")
        print("="*60)
        print("🌐 平台正在启动，请稍候...")
        print("   访问地址: http://localhost:8501")
        print("   按 Ctrl+C 可以停止服务")
        print("="*60)
        # 启动streamlit
        process = subprocess.Popen(
            [sys.executable, '-m', 'streamlit', 'run', 'app.py', '--server.port', '8501'],
            cwd=os.getcwd()
        )
        import time
        time.sleep(3)
        if process.poll() is None:
            print("\n✅ Streamlit已成功启动！")
            print("🌐 请在浏览器中打开: http://localhost:8501")
            utils.set_state(success=True)
        else:
            print("\n❌ 启动失败，请手动运行: streamlit run app.py")
            utils.set_state(success=False)
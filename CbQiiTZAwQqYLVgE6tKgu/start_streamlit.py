import subprocess
import sys
import os
print("🚀 正在启动Streamlit平台...")
print(f"工作目录: {os.getcwd()}")
# 使用subprocess启动streamlit
cmd = [sys.executable, '-m', 'streamlit', 'run', 'app.py', '--server.port', '8501', '--server.headless', 'true']
print(f"执行命令: {' '.join(cmd)}")
print("\n📢 平台启动中，请稍候...")
print("   访问地址: http://localhost:8501")
print("\n⚠️ 注意：如果浏览器没有自动打开，请手动访问上述地址")
# 启动streamlit
process = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    cwd=os.getcwd()
)
# 等待几秒检查是否启动成功
import time
time.sleep(5)
# 检查进程是否还在运行
if process.poll() is None:
    print("\n✅ Streamlit已成功启动！")
    print("🌐 请在浏览器中打开: http://localhost:8501")
else:
    stdout, stderr = process.communicate()
    print(f"\n❌ 启动失败！")
    print(f"STDOUT: {stdout[-500:]}")
    print(f"STDERR: {stderr[-500:]}")
utils.set_state(success=process.poll() is None)
import subprocess
import sys
import time
import os
print("🚀 正在启动全国心理健康治理决策支持平台...")
print("   命令: streamlit run app.py --server.port 8501")
print("\n🌐 启动后，平台将在浏览器中打开，默认地址: http://localhost:8501")
print("\n⏳ 正在启动，请稍候...\n")
# 启动Streamlit
try:
    cmd = [sys.executable, '-m', 'streamlit', 'run', 'app.py', '--server.port', '8501']
    # 在后台启动
    if sys.platform.startswith('win'):
        # Windows
        proc = subprocess.Popen(
            cmd, 
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
    else:
        # Linux/Mac
        proc = subprocess.Popen(cmd)
    # 等待几秒让服务启动
    time.sleep(3)
    if proc.poll() is None:
        print("✅ 平台启动成功！")
        print("\n📋 访问地址:")
        print("   👉 本地访问: http://localhost:8501")
        print("\n💡 如果浏览器没有自动打开，请手动复制上述地址到浏览器地址栏！")
        print("\n🎉 欢迎使用全国心理健康治理决策支持平台！")
        utils.set_state(success=True, port=8501, pid=proc.pid)
    else:
        stdout, stderr = proc.communicate()
        print(f"❌ 启动失败，返回码: {proc.returncode}")
        print(f"错误信息: {stderr}")
        utils.set_state(success=False, error=f"启动失败: {stderr}")
except Exception as e:
    print(f"❌ 启动异常: {str(e)}")
    utils.set_state(success=False, error=str(e))
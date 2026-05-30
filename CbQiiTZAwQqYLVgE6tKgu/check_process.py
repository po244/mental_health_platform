import subprocess
import sys
import socket
print("🔍 检查8501端口状态...")
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
result = sock.connect_ex(('localhost', 8501))
if result == 0:
    print("✅ 8501端口正在监听，Streamlit应该已经在运行")
else:
    print("❌ 8501端口未监听，Streamlit未启动或启动失败")
sock.close()
print("\n🔍 检查Streamlit进程...")
try:
    if sys.platform.startswith('win'):
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe'], 
                              capture_output=True, text=True)
        print(result.stdout)
    else:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        for line in result.stdout.split('\n'):
            if 'streamlit' in line.lower():
                print(line)
except Exception as e:
    print(f"检查进程失败: {e}")
utils.set_state(success=True)
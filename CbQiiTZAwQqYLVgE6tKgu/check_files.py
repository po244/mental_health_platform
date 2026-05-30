import os
print("📂 当前目录文件列表：")
files = os.listdir('.')
for f in sorted(files):
    if os.path.isfile(f):
        size = os.path.getsize(f)
        print(f"  📄 {f} ({size} 字节)")
    elif os.path.isdir(f):
        print(f"  📁 {f}/")
print()
# 检查关键文件
key_files = ['app.py', 'generate_data.py', 'requirements.txt']
for f in key_files:
    if os.path.exists(f):
        print(f"✅ {f} 存在")
    else:
        print(f"❌ {f} 缺失")
utils.set_state(success=True)
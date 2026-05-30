import os
files = os.listdir('.')
print("当前目录文件列表:")
for f in sorted(files):
    size = os.path.getsize(f) if os.path.isfile(f) else 0
    print(f"  {f} ({size} bytes)")
utils.set_state(success=True)
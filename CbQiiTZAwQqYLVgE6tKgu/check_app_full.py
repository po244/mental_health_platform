with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
# 读取完整的app.py内容，看路由部分
print("📋 app.py 完整内容：")
print("=" * 80)
for i, line in enumerate(lines, 1):
    print(f"{i:3d}: {line.rstrip()}")
utils.set_state(success=True)
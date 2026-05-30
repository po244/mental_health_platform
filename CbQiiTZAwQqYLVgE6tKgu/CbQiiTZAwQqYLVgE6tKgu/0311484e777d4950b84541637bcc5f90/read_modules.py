import os
# 检查所有Python文件
py_files = [f for f in os.listdir('.') if f.endswith('.py')]
print("Python文件列表:")
for f in sorted(py_files):
    print(f"  {f}")
# 读取resource_matching.py的前几行
if os.path.exists('resource_matching.py'):
    with open('resource_matching.py', 'r', encoding='utf-8') as f:
        content = f.read()
    print(f"\nresource_matching.py: {len(content)} 字符")
    print("前200字符:", content[:200])
utils.set_state(success=True)
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()
print("当前app.py内容：")
print("="*50)
print(content[:500])
print("="*50)
# 添加路径修复
import sys
import os
if 'sys.path.insert' not in content:
    # 在开头添加路径设置
    new_content = f'''import sys
import os
# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
{content}'''
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("\n✅ 已修复模块导入路径问题！")
else:
    print("\n⚠️ 路径已经添加过了")
utils.set_state(success=True)
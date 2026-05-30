import ast
import os
file_path = 'macro_trend_monitoring.py'
if os.path.exists(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 解析Python文件查找所有函数定义
    try:
        tree = ast.parse(content)
        functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        print(f"✅ {file_path} 中定义的函数有：")
        for func in functions:
            print(f"  - {func}")
    except Exception as e:
        print(f"❌ 解析失败: {e}")
else:
    print(f"❌ 文件不存在: {file_path}")
utils.set_state(success=True)
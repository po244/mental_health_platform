import ast
import os
modules = {
    'macro_trend_monitoring.py': 'render_trend_monitoring',
    'risk_warning.py': 'render_risk_warning',
    'resource_matching.py': 'render_resource_matching',
    'governance_strategy.py': 'render_governance_strategy',
    'factor_analysis.py': 'render_factor_analysis',
    'digital_service.py': 'render_digital_service'
}
print("📋 各模块实际定义的函数名：")
print("="*60)
for file, expected in modules.items():
    if os.path.exists(file):
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
        try:
            tree = ast.parse(content)
            functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            # 找最可能的渲染函数
            render_funcs = [f for f in functions if f.startswith('render')]
            actual = render_funcs[0] if render_funcs else '未找到'
            match = "✅" if actual == expected else "❌"
            print(f"{match} {file}")
            print(f"   期望: {expected}")
            print(f"   实际: {actual}")
        except Exception as e:
            print(f"❌ {file}: 解析失败 - {e}")
    else:
        print(f"❌ {file}: 文件不存在")
utils.set_state(success=True)
# 检查 macro_trend_monitoring.py 的函数名
with open('macro_trend_monitoring.py', 'r', encoding='utf-8') as f:
    content = f.read()
print("📄 macro_trend_monitoring.py 当前函数名检查:")
lines = content.splitlines()
for i, line in enumerate(lines[:50]):
    if 'def render' in line:
        print(f"Line {i+1}: {line.strip()}")
# 修复函数名
if 'def macro_trend_monitoring' in content:
    content = content.replace(
        'def macro_trend_monitoring(df):', 
        'def render_macro_trend_monitoring(df):'
    )
    with open('macro_trend_monitoring.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ 已修复函数名为 render_macro_trend_monitoring")
else:
    print("⚠️ 函数定义不在预期位置，需要查找")
    for i, line in enumerate(lines):
        if line.startswith('def '):
            print(f"  Line {i+1}: {line.strip()}")
# 检查 governance_strategy.py 第241行
with open('governance_strategy.py', 'r', encoding='utf-8') as f:
    lines_gs = f.readlines()
print("\n📄 governance_strategy.py 第240-245行:")
for i in range(max(0, 239), min(len(lines_gs), 246)):
    print(f"  Line {i+1}: {repr(lines_gs[i])}")
utils.set_state(success=True)
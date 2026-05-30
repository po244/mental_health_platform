import os
# 读取app.py
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()
# 修复导入
content = content.replace(
    'from macro_trend_monitoring import render_trend_monitoring',
    'from macro_trend_monitoring import render_macro_trend_monitoring'
)
# 修复调用
content = content.replace(
    'render_trend_monitoring()',
    'render_macro_trend_monitoring()'
)
# 写回
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("✅ 已修复 app.py 中的函数名不匹配问题！")
print("   render_trend_monitoring -> render_macro_trend_monitoring")
utils.set_state(success=True)
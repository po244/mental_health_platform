with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()
# 修复调用处的函数名
content = content.replace('render_trend_monitoring(df)', 'render_macro_trend_monitoring(df)')
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("✅ 已修复 app.py 中的函数调用名称！")
print("   render_trend_monitoring(df) -> render_macro_trend_monitoring(df)")
utils.set_state(success=True)
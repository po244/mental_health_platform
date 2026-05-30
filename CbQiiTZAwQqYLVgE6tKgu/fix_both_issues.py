# 1. 修复 macro_trend_monitoring 函数名
with open('macro_trend_monitoring.py', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace(
    'def render_trend_monitoring(df):', 
    'def render_macro_trend_monitoring(df):'
)
with open('macro_trend_monitoring.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("✅ 已修复 macro_trend_monitoring.py 函数名")
# 2. 修复 governance_strategy.py 引号问题
with open('governance_strategy.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
# 修复第241行（索引从0开始是240）
old_line = lines[240]
new_line = old_line.replace('"🔄 "监测', '    st.subheader("🔄 \"监测')
lines[240] = new_line
with open('governance_strategy.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print("✅ 已修复 governance_strategy.py 引号语法错误")
print("\n🎉 修复完成，请重新验证！")
utils.set_state(success=True)
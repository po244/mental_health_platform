# ============== 1. 完整修复 macro_trend_monitoring.py ==============
with open('macro_trend_monitoring.py', 'r', encoding='utf-8') as f:
    content = f.read()
# 替换所有不正确的函数名
import re
content = re.sub(r'def render_\w+\(df\):', 'def render_macro_trend_monitoring(df):', content)
with open('macro_trend_monitoring.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("✅ 已完全修复 macro_trend_monitoring.py 函数名")
# ============== 2. 完整修复 governance_strategy.py 第241行 ==============
with open('governance_strategy.py', 'r', encoding='utf-8') as f:
    content = f.readlines()
# 第241行（索引240）引号问题，直接重写整行
# 原问题是双引号嵌套双引号，我们改成单引号
content[240] = "    st.subheader('🔄 \"监测-预警-配置-干预\"闭环治理框架')\n"
with open('governance_strategy.py', 'w', encoding='utf-8') as f:
    f.writelines(content)
print("✅ 已完全修复 governance_strategy.py 引号语法错误")
utils.set_state(success=True)
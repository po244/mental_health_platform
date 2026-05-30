with open('governance_strategy.py', 'r', encoding='utf-8') as f:
    content = f.read()
# 查找 add_annotation 中包含 xend yend 的代码块
import re
pattern = r'fig_cycle\.add_annotation\(.*?xend.*?\)'
matches = re.findall(pattern, content, re.DOTALL)
if matches:
    print(f"🔍 找到 {len(matches)} 处包含 xend 的注释")
    for match in matches:
        print(f"   原始代码: {match[:100]}...")
# 替换 xend -> x, yend -> y, x -> xref, y -> yref
# 实际上 Plotly 使用 ax, ay 表示箭头尾部坐标，x,y 表示箭头头部
content = content.replace('xend', 'ax').replace('yend', 'ay')
print("✅ 已将 xend -> ax, yend -> ay")
print("   这是 Plotly 新版本标准的箭头表示方式")
with open('governance_strategy.py', 'w', encoding='utf-8') as f:
    f.write(content)
utils.set_state(success=True)
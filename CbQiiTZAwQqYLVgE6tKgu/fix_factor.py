with open('factor_analysis.py', 'r', encoding='utf-8') as f:
    content = f.read()
# 修复 vmin/vmax 参数为 Plotly Express 标准写法
content = content.replace('vmin=-1, vmax=1', 'range_color=[-1, 1]')
# 兼容可能的分行写法
content = content.replace('vmin=-1,\n        vmax=1', 'range_color=[-1, 1]')
with open('factor_analysis.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("✅ 已修复 factor_analysis.py 中的 vmin/vmax 参数！")
print("   vmin/vmax -> range_color=[-1, 1]")
utils.set_state(success=True)
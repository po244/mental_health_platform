with open('governance_strategy.py', 'r', encoding='utf-8') as f:
    content = f.read()
# 修复第266行：删除重复的 ax=0, ay=0, xref='x', yref='y'
# 原来这行是 xend=0, yend=0, xref='x', yref='y'，现在应该删除
old = """            fig_cycle.add_annotation(
                x=x, y=y, ax=next_x, ay=next_y,
                arrowhead=2, arrowsize=1, showarrow=True,
                ax=0, ay=0, xref='x', yref='y'
            )"""
new = """            fig_cycle.add_annotation(
                x=x, y=y, ax=next_x, ay=next_y,
                arrowhead=2, arrowsize=1, showarrow=True,
                xref='x', yref='y'
            )"""
if old in content:
    content = content.replace(old, new)
    print("✅ 已修复第266行重复的 ax/ay 参数！")
else:
    print("⚠️ 直接替换没匹配到，尝试逐行修复...")
    # 逐行修复
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'ax=0, ay=0, xref=' in line and i > 0 and 'ax=' in lines[i-1]:
            # 这是重复行，删除 ax=0, ay=0, 保留 xref, yref
            lines[i] = line.replace('ax=0, ay=0, ', '')
            print(f"   已修复第 {i+1} 行")
            break
    content = '\n'.join(lines)
# 同样修复第272行
old2 = """        x=4, y=4, ax=0, ay=0,
        arrowhead=2, arrowsize=1, showarrow=True,
        ax=50, ay=0, xref='x', yref='y', text='',
        axref='x', ayref='y'"""
new2 = """        x=4, y=4, ax=0, ay=0,
        arrowhead=2, arrowsize=1, showarrow=True,
        xref='x', yref='y', text='',
        axref='x', ayref='y'"""
if old2 in content:
    content = content.replace(old2, new2)
    print("✅ 已修复第272行重复的 ax/ay 参数！")
else:
    # 逐行修复第272行
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'ax=50, ay=0, xref=' in line:
            lines[i] = line.replace('ax=50, ay=0, ', '')
            print(f"   已修复第 {i+1} 行")
            break
    content = '\n'.join(lines)
with open('governance_strategy.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("\n✅ governance_strategy.py 已全部修复！")
utils.set_state(success=True)
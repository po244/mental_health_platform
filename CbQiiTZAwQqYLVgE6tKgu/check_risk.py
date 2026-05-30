# 检查 risk_warning.py 中 risk_label 的使用位置
with open('risk_warning.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
print("🔍 查找 risk_label 相关代码：")
print("="*70)
for i, line in enumerate(lines, 1):
    if 'risk_label' in line or '风险等级' in line:
        print(f"{i:3d}: {line.rstrip()}")
utils.set_state(success=True)
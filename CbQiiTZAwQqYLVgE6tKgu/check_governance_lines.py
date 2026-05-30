with open('governance_strategy.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
print("🔍 查看 governance_strategy.py 第260-280行：")
print("="*70)
for i in range(259, min(280, len(lines))):
    print(f"{i+1:3d}: {lines[i].rstrip()}")
utils.set_state(success=True)
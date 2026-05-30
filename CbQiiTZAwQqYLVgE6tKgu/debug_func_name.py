with open('macro_trend_monitoring.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
print("🔍 查找所有 def 语句:")
for i, line in enumerate(lines):
    if line.strip().startswith('def '):
        print(f"  Line {i+1}: {line.strip()}")
utils.set_state(success=True)
import os
print("📂 检查当前目录文件结构...\n")
required_files = [
    'app.py',
    'macro_trend_monitoring.py',
    'risk_warning.py',
    'resource_matching.py',
    'governance_strategy.py',
    'factor_analysis.py',
    'digital_service.py',
    'generate_data.py',
    'requirements.txt',
    'README.md',
    'Dockerfile'
]
found = []
missing = []
for f in required_files:
    if os.path.exists(f):
        size = os.path.getsize(f)
        found.append((f, size))
        print(f"✅ {f} - {size} 字节")
    else:
        missing.append(f)
        print(f"❌ {f} - 缺失")
# 检查data目录
print("\n📂 检查data目录...")
if os.path.exists('data'):
    data_files = os.listdir('data')
    for f in data_files:
        if f.endswith('.csv'):
            size = os.path.getsize(f'data/{f}')
            print(f"✅ data/{f} - {size} 字节")
else:
    print("⚠️ data目录不存在")
print("\n📊 项目文件统计:")
print(f"  找到: {len(found)} 个文件")
print(f"  缺失: {len(missing)} 个文件")
if missing:
    print(f"  缺失文件: {missing}")
utils.set_state(success=len(missing) == 0, found=len(found), missing=len(missing))
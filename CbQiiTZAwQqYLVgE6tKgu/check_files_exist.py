import os
import sys
print("当前工作目录:", os.getcwd())
print("\nPython搜索路径:")
for p in sys.path:
    print(f"  {p}")
print("\n文件列表:")
files = [
    'macro_trend_monitoring.py',
    'risk_warning.py', 
    'resource_matching.py',
    'governance_strategy.py',
    'factor_analysis.py',
    'digital_service.py',
    'app.py',
    'requirements.txt',
    'Dockerfile',
    'README.md'
]
all_exist = True
for f in files:
    if os.path.exists(f):
        size = os.path.getsize(f)
        print(f"  ✅ {f} ({size} bytes)")
    else:
        print(f"  ❌ {f} - 不存在")
        all_exist = False
print(f"\n所有文件存在: {all_exist}")
utils.set_state(success=all_exist)
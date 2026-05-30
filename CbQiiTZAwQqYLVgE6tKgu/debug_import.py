import os
import sys
print(f"当前工作目录: {os.getcwd()}")
print(f"Python路径: {sys.path[:3]}")
print()
# 检查文件是否存在
files = ['macro_trend_monitoring.py', 'risk_warning.py', 'resource_matching.py', 
         'governance_strategy.py', 'factor_analysis.py', 'digital_service.py']
for f in files:
    full_path = os.path.join(os.getcwd(), f)
    if os.path.exists(full_path):
        size = os.path.getsize(full_path)
        print(f"✅ {f} 存在 ({size} 字节)")
        # 读前200字符看看内容
        with open(full_path, 'r', encoding='utf-8') as fh:
            first_line = fh.readline().strip()
            print(f"   第一行: {first_line[:80]}")
    else:
        print(f"❌ {f} 不存在")
utils.set_state(success=True)
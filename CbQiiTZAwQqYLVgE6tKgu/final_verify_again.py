import sys
import os
import importlib
# 添加当前目录到搜索路径
sys.path.insert(0, os.getcwd())
print("🔍 最终验证各模块导入...")
modules = [
    'macro_trend_monitoring',
    'risk_warning',
    'resource_matching', 
    'governance_strategy',
    'factor_analysis',
    'digital_service'
]
all_ok = True
for mod_name in modules:
    try:
        mod = importlib.import_module(mod_name)
        func_name = 'render_' + mod_name
        if hasattr(mod, func_name):
            print(f"✅ {mod_name}: OK (函数 {func_name} 存在)")
        else:
            print(f"⚠️ {mod_name}: 模块加载成功，但未找到 {func_name}")
            all_ok = False
    except Exception as e:
        print(f"❌ {mod_name}: 导入失败 - {str(e)}")
        all_ok = False
print("\n📋 检查所有文件存在:")
files = [
    'app.py',
    'macro_trend_monitoring.py',
    'risk_warning.py',
    'resource_matching.py', 
    'governance_strategy.py',
    'factor_analysis.py',
    'digital_service.py',
    'generate_data.py',
    'requirements.txt',
    'Dockerfile',
    'README.md',
    'data/mental_health_burden.csv'
]
all_exist = True
for f in files:
    if os.path.exists(f):
        size = os.path.getsize(f)
        print(f"  ✅ {f} ({size} bytes)")
    else:
        print(f"  ❌ {f} - 不存在")
        all_exist = False
if all_ok and all_exist:
    print("\n🎉 🎉 所有验证通过！平台开发完成！")
    print("\n🚀 启动平台请执行:")
    print("   streamlit run app.py")
else:
    print("\n⚠️ 仍有问题需要修复")
utils.set_state(success=all_ok and all_exist)
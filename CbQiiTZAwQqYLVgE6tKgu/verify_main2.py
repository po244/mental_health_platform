import sys
import importlib
print("🔍 验证各模块导入...")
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
if all_ok:
    print("\n🎉 所有模块导入验证通过！")
    print("可以运行 streamlit run app.py 启动平台")
else:
    print("\n⚠️ 部分模块验证失败，请检查错误")
# 检查主app.py
import os
if os.path.exists('app.py'):
    print(f"\n📄 app.py 存在，大小: {os.path.getsize('app.py)} bytes")
else:
    print("\n❌ app.py 不存在")
utils.set_state(success=all_ok)
import sys
import os
print("🔍 验证模块导入...")
# 先检查app.py能否正常导入
try:
    # 测试导入各模块
    import macro_trend_monitoring
    print("  ✅ macro_trend_monitoring")
    import risk_warning
    print("  ✅ risk_warning")
    import resource_matching
    print("  ✅ resource_matching")
    import governance_strategy
    print("  ✅ governance_strategy")
    import factor_analysis
    print("  ✅ factor_analysis")
    import digital_service
    print("  ✅ digital_service")
    print("\n🎉 所有模块导入成功！")
except Exception as e:
    print(f"\n❌ 导入失败: {e}")
    utils.set_state(success=False, error=str(e))
    raise
# 检查函数名
modules = {
    'macro_trend_monitoring': 'render_trend_monitoring',
    'risk_warning': 'render_risk_warning', 
    'resource_matching': 'render_resource_matching',
    'governance_strategy': 'render_governance_strategy',
    'factor_analysis': 'render_factor_analysis',
    'digital_service': 'render_digital_service'
}
print("\n🔍 检查函数名...")
import importlib
for mod_name, func_name in modules.items():
    mod = importlib.import_module(mod_name)
    if hasattr(mod, func_name):
        print(f"  ✅ {mod_name}.{func_name}()")
    else:
        print(f"  ❌ {mod_name}.{func_name}() 不存在!")
        # 列出模块中的函数
        funcs = [name for name in dir(mod) if name.startswith('render_')]
        print(f"     可用函数: {funcs}")
print("\n✅ 验证完成！准备启动平台...")
print("\n📢 启动命令: streamlit run app.py")
utils.set_state(success=True)
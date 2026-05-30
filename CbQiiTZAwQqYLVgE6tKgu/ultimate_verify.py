import sys
import os
import importlib
# 添加当前目录到搜索路径
sys.path.insert(0, os.getcwd())
print("🔍 最终终极验证...")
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
    print("\n🥳 所有模块都完美通过！")
    print("\n📦 已生成文件清单:")
    total = 0
    for f in os.listdir('.'):
        if os.path.isfile(f) and (f.endswith('.py') or f.endswith('.md') 
                                  or f.endswith('.txt') or f.endswith('Dockerfile')):
            size = os.path.getsize(f)
            total += size
            print(f"   • {f} ({size} 字节)")
    print(f"\n📊 总代码量: {total} 字节")
    print("\n🚀 启动命令:")
    print("   1. 安装依赖: pip install -r requirements.txt")
    print("   2. 启动应用: streamlit run app.py")
    print("   3. 在浏览器打开: http://localhost:8501")
utils.set_state(success=all_ok)
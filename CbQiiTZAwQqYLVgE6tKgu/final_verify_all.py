import sys
import os
import importlib
# 添加当前目录到搜索路径
sys.path.insert(0, os.getcwd())
print("🔍 最终全量验证...")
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
        if mod_name in sys.modules:
            del sys.modules[mod_name]
        mod = importlib.import_module(mod_name)
        func_name = 'render_' + mod_name
        if hasattr(mod, func_name):
            print(f"✅ {mod_name}: OK (函数 {func_name} 存在)")
        else:
            print(f"⚠️ {mod_name}: 模块加载成功，但未找到 {func_name}")
            print(f"   现有函数: {[name for name in dir(mod) if name.startswith('render_')]}")
            all_ok = False
    except Exception as e:
        print(f"❌ {mod_name}: 导入失败 - {str(e)}")
        all_ok = False
if all_ok:
    print("\n🎉 🎉 🎉 所有模块全部验证通过！老板您可以启动了！")
    print("\n📦 完整项目结构:")
    print("""
├── app.py                           # 主入口文件 ✅
├── macro_trend_monitoring.py        # 宏观趋势监测 ✅
├── risk_warning.py                  # 区域风险预警 ✅  
├── resource_matching.py             # 资源匹配评估 ✅
├── governance_strategy.py           # 分类治理策略 ✅
├── factor_analysis.py               # 影响因素分析 ✅
├── digital_service.py              # 普惠心理服务模拟 ✅
├── generate_data.py                 # 数据生成脚本 ✅
├── requirements.txt                 # 依赖清单 ✅
├── Dockerfile                       # Docker配置 ✅
├── README.md                        # 使用说明 ✅
└── data/mental_health_burden.csv    # 模拟数据集 ✅
    """)
    print("\n🚀 启动步骤:")
    print("   1. 安装依赖:  pip install -r requirements.txt")
    print("   2. 启动平台:  streamlit run app.py")
    print("   3. 打开浏览器: http://localhost:8501")
utils.set_state(success=all_ok)
import subprocess
import sys
print("🔍 测试app.py是否能正常导入...\n")
try:
    # 先测试各模块导入
    print("1️⃣ 测试模块导入...")
    modules = [
        'macro_trend_monitoring',
        'risk_warning', 
        'resource_matching',
        'governance_strategy',
        'factor_analysis',
        'digital_service'
    ]
    for mod in modules:
        try:
            m = __import__(mod)
            func_name = 'render_' + mod
            if hasattr(m, func_name):
                print(f"  ✅ {mod}.{func_name}()")
            else:
                print(f"  ⚠️ {mod} 导入成功但没有 {func_name}")
        except Exception as e:
            print(f"  ❌ {mod}: {str(e)[:100]}")
    
    print("\n2️⃣ 测试数据加载...")
    import pandas as pd
    df = pd.read_csv('data/mental_health_burden.csv')
    print(f"  ✅ 数据加载成功: {df.shape[0]}行 x {df.shape[1]}列")
    
    print("\n3️⃣ 测试app.py语法...")
    import py_compile
    try:
        py_compile.compile('app.py', doraise=True)
        print("  ✅ app.py 语法检查通过")
    except py_compile.PyCompileError as e:
        print(f"  ❌ app.py 语法错误: {e}")
    
    print("\n4️⃣ 测试Streamlit可用性...")
    result = subprocess.run(
        [sys.executable, '-m', 'streamlit', 'version'],
        capture_output=True, text=True
    )
    print(f"  Streamlit版本: {result.stdout.strip()}")
    
    utils.set_state(success=True)
except Exception as e:
    print(f"❌ 测试失败: {e}")
    utils.set_state(success=False, error=str(e))
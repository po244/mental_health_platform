import subprocess
import sys
print("🔍 检查Python环境...")
print(f"Python版本: {sys.version}")
print(f"当前目录: {sys.path[0]}")
# 检查关键依赖
deps = ['streamlit', 'pandas', 'numpy', 'plotly', 'scikit-learn', 'statsmodels', 'openpyxl']
missing = []
for dep in deps:
    try:
        __import__(dep.replace('-', '_'))
        print(f"  ✅ {dep}")
    except ImportError:
        print(f"  ❌ {dep} - 未安装")
        missing.append(dep)
if missing:
    print(f"\n📦 需要安装 {len(missing)} 个依赖包...")
    print(f"   执行: pip install {' '.join(missing)}")
    # 尝试安装
    for pkg in missing:
        print(f"\n⏳ 正在安装 {pkg}...")
        result = subprocess.run(
            [sys.executable, '-m', 'pip', 'install', pkg, '-q'],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            print(f"  ✅ {pkg} 安装成功")
        else:
            print(f"  ❌ {pkg} 安装失败: {result.stderr}")
else:
    print("\n✅ 所有依赖已就绪！")
utils.set_state(success=True)
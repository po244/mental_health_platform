import subprocess
import sys
packages = [
    "streamlit>=1.28.0",
    "plotly>=5.18.0",
    "pandas>=2.1.3",
    "numpy>=1.26.2",
    "scikit-learn>=1.3.2",
    "statsmodels>=0.14.1",
    "tensorflow>=2.15.0",
    "scipy>=1.11.4",
    "openpyxl>=3.1.2",
    "xlsxwriter>=3.1.9",
    "matplotlib>=3.8.2",
    "seaborn>=0.13.0"
]
print("开始安装依赖包...")
for pkg in packages:
    print(f"正在安装: {pkg}")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", pkg, "-q"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        print(f"  ✅ {pkg} 安装成功")
    else:
        print(f"  ❌ {pkg} 安装失败: {result.stderr[:100]}")
print("\n所有依赖安装完成！")
utils.set_state(success=True, message="依赖安装完成")
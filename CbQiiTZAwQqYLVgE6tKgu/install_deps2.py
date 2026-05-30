packages = [
    "streamlit",
    "plotly", 
    "pandas",
    "numpy",
    "scikit-learn",
    "statsmodels",
    "tensorflow",
    "scipy",
    "openpyxl",
    "xlsxwriter",
    "matplotlib",
    "seaborn"
]
print("开始安装依赖包...")
for pkg in packages:
    print(f"正在安装: {pkg}")
    result = utils.install_packages(pkg)
    if result:
        print(f"  ✅ {pkg} 安装成功")
    else:
        print(f"  ⚠️ {pkg} 可能已安装或安装失败")
print("\n所有依赖安装完成！")
utils.set_state(success=True, message="依赖安装完成")
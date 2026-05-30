# 安装所需的第三方依赖包
print("📦 正在安装预测模型所需的依赖包...")
# 需要安装的包列表
packages = ['statsmodels', 'scikit-learn']
for pkg in packages:
    print(f"   - 检查 {pkg}...")
    try:
        __import__(pkg.replace('-', '_'))
        print(f"     ✅ {pkg} 已安装")
    except ImportError:
        print(f"     ⏳ 正在安装 {pkg}...")
        utils.install_packages(pkg)
        print(f"     ✅ {pkg} 安装完成")
# tensorflow 比较特殊，单独处理
try:
    import tensorflow
    print("   ✅ tensorflow 已安装")
except ImportError:
    print("   ⏳ 正在安装 tensorflow (这可能需要几分钟)...")
    utils.install_packages('tensorflow')
    print("   ✅ tensorflow 安装完成")
print("\n✅ 所有依赖包安装完毕！")
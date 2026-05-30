# 安装缺失的 six 库
print("🔧 正在修复 tensorflow 依赖问题...")
print("   ⏳ 安装 six 库...")
utils.install_packages('six')
print("   ✅ six 安装完成")
print("\n💡 请重新运行测试代码验证修复效果")
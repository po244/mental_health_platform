import subprocess
import sys
print("🔧 尝试安装 scikit-learn...")
# 尝试多种方式
methods = [
    [sys.executable, '-m', 'pip', 'install', 'scikit-learn'],
    ['pip', 'install', 'scikit-learn'],
    ['pip3', 'install', 'scikit-learn'],
]
for method in methods:
    try:
        result = subprocess.run(method, capture_output=True, text=True, timeout=120)
        if result.returncode == 0:
            print(f"✅ 安装成功: {' '.join(method)}")
            break
        else:
            print(f"⚠️ {' '.join(method)} 失败: {result.stderr[:200]}")
    except Exception as e:
        print(f"⚠️ {' '.join(method)} 异常: {str(e)[:200]}")
# 验证
try:
    import sklearn
    print(f"✅ scikit-learn 版本: {sklearn.__version__}")
    utils.set_state(success=True)
except ImportError:
    print("❌ scikit-learn 仍未安装，但资源匹配模块需要它")
    print("💡 请手动执行: pip install scikit-learn")
    utils.set_state(success=False)
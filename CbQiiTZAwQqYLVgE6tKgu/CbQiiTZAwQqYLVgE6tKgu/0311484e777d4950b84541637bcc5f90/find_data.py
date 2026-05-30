import os
import glob
print("🔍 正在搜索 mental_health_burden.csv 文件...")
print("=" * 60)
# 从当前目录向上搜索
current = os.getcwd()
print(f"当前目录：{current}")
# 搜索当前目录及所有子目录
all_files = glob.glob("**/*mental_health*.csv", recursive=True)
if all_files:
    print(f"\n✅ 找到相关文件:")
    for f in all_files:
        print(f"  - {f}")
else:
    print("\n❌ 当前目录未找到相关文件")
# 搜索父目录
parent_dirs = []
p = current
for _ in range(5):
    parent = os.path.dirname(p)
    if parent == p:
        break
    parent_dirs.append(parent)
    p = parent
print(f"\n📂 搜索父目录...")
for pd_dir in parent_dirs[:3]:
    files = glob.glob(os.path.join(pd_dir, "**/*mental_health*.csv"), recursive=True)
    if files:
        print(f"\n✅ 在 {pd_dir} 的子孙目录中找到:")
        for f in files:
            print(f"  - {f}")
# 检查 data 目录
data_dirs = glob.glob("**/data", recursive=True)
print(f"\n📁 搜索 data 目录...")
for dd in data_dirs:
    if os.path.exists(dd):
        contents = os.listdir(dd)
        csv_files = [f for f in contents if f.endswith('.csv')]
        if csv_files:
            print(f"\n✅ {dd} 目录中的 CSV 文件:")
            for f in csv_files:
                print(f"  - {f}")
utils.set_state(success=True)
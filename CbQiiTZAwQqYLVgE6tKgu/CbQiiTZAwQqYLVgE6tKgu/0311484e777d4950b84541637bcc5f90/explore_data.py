import pandas as pd
import os
# 探索数据文件
data_path = "data/mental_health_burden.csv"
if os.path.exists(data_path):
    df = pd.read_csv(data_path)
    print("=" * 60)
    print("📊 数据文件加载成功！")
    print("=" * 60)
    print(f"\n🔢 数据形状: {df.shape[0]} 行 × {df.shape[1]} 列")
    print(f"\n📋 列名列表:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i:2d}. {col}")
    
    print(f"\n📝 前5行数据预览:")
    print(df.head().to_string())
    
    print(f"\n📊 数据类型:")
    print(df.dtypes.to_string())
    
    print(f"\n🔍 缺失值统计:")
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    missing_df = pd.DataFrame({'缺失数': missing, '缺失率(%)': missing_pct})
    print(missing_df[missing_df['缺失数'] > 0].to_string())
    
    print(f"\n📈 数值列描述统计:")
    print(df.describe().to_string())
    
    # 检查省份列
    province_cols = [c for c in df.columns if '省' in c or 'province' in c.lower() or '地区' in c or 'region' in c.lower()]
    print(f"\n🏙️ 可能的省份/地区列: {province_cols}")
    
    # 检查年份列
    year_cols = [c for c in df.columns if '年' in c or 'year' in c.lower() or '时间' in c]
    print(f"\n📅 可能的年份列: {year_cols}")
    
    # 检查负担相关列
    burden_cols = [c for c in df.columns if any(kw in c for kw in ['自杀', '患病', 'DALY', '负担', 'burden', 'suicide', 'prevalence'])]
    print(f"\n🏥 可能的负担指标列: {burden_cols}")
    
    # 检查资源相关列
    resource_cols = [c for c in df.columns if any(kw in c for kw in ['医师', '机构', '床位', '预算', '资源', 'doctor', 'hospital', 'bed', 'budget', 'resource'])]
    print(f"\n💊 可能的资源指标列: {resource_cols}")
    
    utils.set_state(success=True, columns=list(df.columns), shape=df.shape)
else:
    print(f"❌ 文件不存在: {data_path}")
    print(f"当前目录: {os.getcwd()}")
    print(f"目录内容: {os.listdir('.')}")
    if os.path.exists('data'):
        print(f"data目录内容: {os.listdir('data')}")
    utils.set_state(success=False, error="文件不存在")
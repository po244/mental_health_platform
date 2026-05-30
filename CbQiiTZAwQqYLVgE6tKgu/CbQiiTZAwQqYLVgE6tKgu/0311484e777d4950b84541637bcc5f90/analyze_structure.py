import pandas as pd
import os
# 使用绝对路径读取数据
data_path = r"C:\Users\31391\aipywork\CbQiiTZAwQqYLVgE6tKgu\data\mental_health_burden.csv"
df = pd.read_csv(data_path)
print("=" * 80)
print("📊 数据结构分析报告")
print("=" * 80)
print(f"\n🔢 数据形状：{df.shape[0]} 行 × {df.shape[1]} 列")
print(f"\n📋 完整列名列表:")
for i, col in enumerate(df.columns, 1):
    print(f"  {i:2d}. {col}")
print(f"\n📝 前 3 行数据预览:")
print(df.head(3).to_string())
print(f"\n📊 数据类型:")
for col, dtype in df.dtypes.items():
    print(f"  {col}: {dtype}")
print(f"\n🔍 缺失值统计:")
missing = df.isnull().sum()
missing_pct = (missing / len(df) * 100).round(2)
missing_df = pd.DataFrame({'缺失数': missing, '缺失率 (%)': missing_pct})
print(missing_df[missing_df['缺失数'] > 0].to_string() if any(missing > 0) else "  无缺失值 ✓")
# 智能识别列类型
print("\n" + "=" * 80)
print("🏷️  列类型智能识别")
print("=" * 80)
# 省份/地区列
province_like = [c for c in df.columns if any(kw in c.lower() for kw in ['province', 'region', '省', '市', '地区', 'area'])]
print(f"\n🏙️  省份/地区列：{province_like}")
# 年份/时间列
year_like = [c for c in df.columns if any(kw in c.lower() for kw in ['year', 'time', '年', 'period', '日期'])]
print(f"\n📅 年份/时间列：{year_like}")
# 负担指标（需求端）
burden_keywords = ['自杀', 'suicide', '患病', 'prevalence', 'daly', '负担', 'burden', '抑郁', 'depression', '焦虑', 'anxiety', '障碍', 'disorder']
burden_like = [c for c in df.columns if any(kw in c.lower() for kw in burden_keywords)]
print(f"\n🏥 负担指标列（需求端）：{burden_like}")
# 资源指标（供给端）
resource_keywords = ['医师', 'doctor', 'physician', '机构', 'institution', 'hospital', '床位', 'bed', '预算', 'budget', '经费', 'funding', 'resource', '资源', '人员', 'staff', 'psychologist', '心理', '精神']
resource_like = [c for c in df.columns if any(kw in c.lower() for kw in resource_keywords)]
print(f"\n💊 资源指标列（供给端）：{resource_like}")
# 其他数值列
numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
other_numeric = [c for c in numeric_cols if c not in burden_like and c not in resource_like and c not in year_like]
print(f"\n📈 其他数值列：{other_numeric}")
# 输出关键信息供后续使用
print("\n" + "=" * 80)
print("💡 建议的列映射（供函数参考）")
print("=" * 80)
if province_like:
    print(f"省份列：{province_like[0]}")
if year_like:
    print(f"年份列：{year_like[0]}")
print(f"负担指标：{burden_like}")
print(f"资源指标：{resource_like}")
utils.set_state(success=True, columns=list(df.columns), shape=df.shape, 
                province_cols=province_like, year_cols=year_like,
                burden_cols=burden_like, resource_cols=resource_like)
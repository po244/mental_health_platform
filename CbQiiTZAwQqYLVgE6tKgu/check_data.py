import pandas as pd
df = pd.read_csv('data/mental_health_burden.csv')
print("📊 数据列名：")
print(df.columns.tolist())
print(f"\n数据量：{len(df)} 行")
print(f"年份范围：{df['year'].min()} - {df['year'].max()}")
utils.set_state(success=True)
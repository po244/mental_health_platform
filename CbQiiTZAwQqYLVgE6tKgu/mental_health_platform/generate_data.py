"""
生成模拟数据 - 全国31省份2005-2024心理健康面板数据
数据结构：平衡面板数据 (31省份 × 20年 = 620条观测)
变量说明：
- province: 省份名称
- region: 区域 (东北/华北/华东/华中/华南/西南/西北)
- year: 年份
- suicide_rate: 自杀死亡率 (每10万人)
- prevalence: 精神障碍患病率 (%)
- daly: 伤残调整寿命年损失 (每10万人)
- psychiatrists_per_100k: 每10万人精神科医师数
- mental_institutions: 精神卫生机构数量
- mental_beds_per_10k: 每万人精神床位数
- mental_health_budget: 人均心理健康经费 (元)
- gdp_per_capita: 人均GDP (元)
- aging_rate: 人口老龄化率 (%)
- health_expenditure: 卫生总费用占GDP比例 (%)
- unemployment_rate: 失业率 (%)
"""
import pandas as pd
import numpy as np
# 省份列表 (31个省级行政区)
provinces = [
    '北京', '天津', '河北', '山西', '内蒙古',
    '辽宁', '吉林', '黑龙江',
    '上海', '江苏', '浙江', '安徽', '福建', '江西', '山东',
    '河南', '湖北', '湖南', '广东', '广西', '海南',
    '重庆', '四川', '贵州', '云南', '西藏',
    '陕西', '甘肃', '青海', '宁夏', '新疆'
][:31]
# 区域划分
region_map = {
    '北京': '华北', '天津': '华北', '河北': '华北', '山西': '华北', '内蒙古': '华北',
    '辽宁': '东北', '吉林': '东北', '黑龙江': '东北',
    '上海': '华东', '江苏': '华东', '浙江': '华东', '安徽': '华东', '福建': '华东', '江西': '华东', '山东': '华东',
    '河南': '华中', '湖北': '华中', '湖南': '华中',
    '广东': '华南', '广西': '华南', '海南': '华南',
    '重庆': '西南', '四川': '西南', '贵州': '西南', '云南': '西南', '西藏': '西南',
    '陕西': '西北', '甘肃': '西北', '青海': '西北', '宁夏': '西北', '新疆': '西北'
}
np.random.seed(42)  # 固定随机种子，可复现
data = []
years = range(2005, 2025)  # 20年数据
base_suicide = np.random.uniform(4, 16, size=31)
base_prev = np.random.uniform(12, 22, size=31)
base_daly = np.random.uniform(1200, 2800, size=31)
base_psych = np.random.uniform(0.8, 3.2, size=31)
for p_idx, province in enumerate(provinces):
    region = region_map[province]
    trend_suicide = 0.02 + (p_idx / 31) * 0.02
    trend_prev = 0.15 + (p_idx / 31) * 0.08
    trend_daly = 20 + (p_idx / 31) * 10
    trend_psych = 0.03 + (p_idx / 31) * 0.02
    
    for year in years:
        t = year - 2005
        suicide_rate = base_suicide[p_idx] + trend_suicide * t + np.random.normal(0, 0.3)
        prevalence = base_prev[p_idx] + trend_prev * t + np.random.normal(0, 0.25)
        daly = base_daly[p_idx] + trend_daly * t + np.random.normal(0, 25)
        psychiatrists_per_100k = base_psych[p_idx] + trend_psych * t + np.random.normal(0, 0.08)
        
        mental_institutions = int(np.random.uniform(10, 200) * (1 + 0.015*t))
        mental_beds_per_10k = np.random.uniform(1.5, 8.5) * (1 + 0.01*t)
        mental_health_budget = np.random.uniform(15, 180) * (1 + 0.04*t)
        gdp_per_capita = 10000 + 1500*t + np.random.normal(0, 2000)
        aging_rate = 7 + 0.12*t + np.random.normal(0, 0.8)
        health_expenditure = 4 + 0.08*t + np.random.normal(0, 0.3)
        unemployment_rate = 3 + 0.03*t + np.random.normal(0, 0.4)
        
        suicide_rate = max(suicide_rate, 1.5)
        prevalence = max(prevalence, 8)
        daly = max(daly, 800)
        psychiatrists_per_100k = max(psychiatrists_per_100k, 0.3)
        
        data.append({
            'province': province,
            'region': region,
            'year': year,
            'suicide_rate': round(suicide_rate, 2),
            'prevalence': round(prevalence, 2),
            'daly': round(daly, 0),
            'psychiatrists_per_100k': round(psychiatrists_per_100k, 2),
            'mental_institutions': mental_institutions,
            'mental_beds_per_10k': round(mental_beds_per_10k, 2),
            'mental_health_budget': round(mental_health_budget, 2),
            'gdp_per_capita': int(round(gdp_per_capita, 0)),
            'aging_rate': round(aging_rate, 2),
            'health_expenditure': round(health_expenditure, 2),
            'unemployment_rate': round(unemployment_rate, 2)
        })
df = pd.DataFrame(data)
print(f"生成完成: {len(df)} 行 × {len(df.columns)} 列")
print(f"省份: {df['province'].nunique()} 个")
print(f"年份: {df['year'].min()} - {df['year'].max()}")
print(f"\n前5行预览:")
print(df.head())
# 保存到data目录
import os
os.makedirs('data', exist_ok=True)
df.to_csv('data/mental_health_burden.csv', index=False, encoding='utf-8')
print(f"\n✅ 已保存到 data/mental_health_burden.csv")
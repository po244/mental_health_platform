# 从SubTask结果看，resource_matching.py已经由SubTask生成，但刚才检查说不存在
# 我重新写入完整的resource_matching.py
resource_code = '''"""
资源匹配评估模块
功能：匹配系数计算、K-means聚类、资源缺口分析、供需失衡报告导出
"""
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from io import BytesIO
import base64
def calculate_matching_coefficient(df):
    """
    计算匹配系数：心理疾病负担 / 医疗资源投入
    返回：包含匹配系数和聚类结果的DataFrame（最新年份）
    """
    latest_year = df['year'].max()
    latest_df = df[df['year'] == latest_year].copy()
    
    # 1. 计算综合负担指数（标准化后取平均）
    burden_vars = ['suicide_rate', 'prevalence', 'daly']
    scaler_burden = StandardScaler()
    burden_scaled = scaler_burden.fit_transform(latest_df[burden_vars])
    latest_df['burden_index'] = burden_scaled.mean(axis=1)
    
    # 2. 计算综合资源指数（标准化后取平均，越高越好）
    resource_vars = ['psychiatrists_per_100k', 'mental_institutions', 
                    'mental_beds_per_10k', 'mental_health_budget']
    scaler_resource = StandardScaler()
    resource_scaled = scaler_resource.fit_transform(latest_df[resource_vars])
    latest_df['resource_index'] = resource_scaled.mean(axis=1)
    
    # 3. 计算匹配系数：负担指数 / 资源指数，值越大说明资源缺口越大
    # 处理负数和零
    latest_df['matching_coef'] = latest_df.apply(
        lambda row: row['burden_index'] / max(row['resource_index'], 0.001) 
        if row['burden_index'] > 0 else row['burden_index'] / max(row['resource_index'], 0.001),
        axis=1
    )
    
    # 4. K-means 聚类为4类
    X_clustering = np.column_stack([latest_df['burden_index'], latest_df['resource_index']])
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    latest_df['cluster'] = kmeans.fit_predict(X_clustering)
    
    # 根据聚类中心重新标记类别
    # 我们需要按(burden, resource)分为四类：
    # 0: 高负担低资源 (burden+, resource-)
    # 1: 高负担高资源 (burden+, resource+)
    # 2: 低负担低资源 (burden-, resource-)
    # 3: 低负担高资源 (burden-, resource+)
    
    centers = kmeans.cluster_centers_
    # 按负担升序，资源降序重新标记
    cluster_info = []
    for i in range(4):
        b, r = centers[i]
        cluster_info.append({'original': i, 'burden': b, 'resource': r})
    
    # 根据负担和资源重新分配标签
    def assign_category(info):
        b = info['burden']
        r = info['resource']
        if b >= 0 and r < 0:
            return 0  # 高负担低资源
        elif b >= 0 and r >= 0:
            return 1  # 高负担高资源
        elif b < 0 and r < 0:
            return 2  # 低负担低资源
        else:
            return 3  # 低负担高资源
    
    # 创建映射
    mapping = {}
    for info in cluster_info:
        mapping[info['original']] = assign_category(info)
    
    latest_df['cluster_id'] = latest_df['cluster'].map(mapping)
    
    cluster_names = {
        0: '高负担低资源',
        1: '高负担高资源', 
        2: '低负担低资源',
        3: '低负担高资源'
    }
    cluster_colors = {
        0: '#e74c3c',
        1: '#f39c12',
        2: '#3498db',
        3: '#2ecc71'
    }
    latest_df['cluster_name'] = latest_df['cluster_id'].map(cluster_names)
    latest_df['cluster_color'] = latest_df['cluster_id'].map(cluster_colors)
    
    # 排序：匹配系数从大到小（缺口大到小）
    latest_df = latest_df.sort_values('matching_coef', ascending=False).reset_index(drop=True)
    
    return latest_df
def create_radar_chart(province_data, var_names, title):
    """创建资源缺口雷达图"""
    categories = ['精神科医师', '机构数量', '床位密度', '经费投入']
    # 标准化值：0-1，值越大资源越少（缺口越大）
    values = []
    for var in var_names:
        val = province_data[var].values[0]
        values.append(val)
    # 闭合雷达图
    values += values[:1]
    categories += categories[:1]
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name=province_data['province'].iloc[0],
        fillcolor='rgba(231, 76, 60, 0.5)',
        line=dict(color='rgba(231, 76, 60, 1)')
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1],
                tickvals=[0, 0.25, 0.5, 0.75, 1],
                ticktext=['充足', '轻度缺口', '中度缺口', '重度缺口', '极重度缺口']
            )
        ),
        showlegend=False,
        title=title,
        height=400
    )
    return fig
def render_resource_matching(df):
    """资源匹配评估模块主函数"""
    st.markdown('<h2 class="sub-header">⚖️ 资源匹配评估模块</h2>', unsafe_allow_html=True)
    
    with st.spinner("🔄 正在计算匹配系数..."):
        result_df = calculate_matching_coefficient(df)
    
    st.subheader("📊 各省资源匹配系数结果")
    st.info("""
    **匹配系数说明**：`匹配系数 = 综合负担指数 / 综合资源指数`
    - 系数越大 → 心理疾病负担越高，相对资源投入越少 → 资源缺口越大
    - 系数越小 → 资源配置相对充足
    """)
    
    # 展示排行榜
    display_df = result_df[[
        'province', 'region', 'cluster_name', 
        'burden_index', 'resource_index', 'matching_coef'
    ]].copy()
    display_df.columns = [
        '省份', '区域', '分类', 
        '负担指数', '资源指数', '匹配系数'
    ]
    display_df = display_df.round(3)
    
    # 条件格式化：匹配系数越大颜色越深
    def color_matching(val):
        try:
            v = float(val)
            if v > 1.5:
                return 'background-color: #ffebee'
            elif v > 0.5:
                return 'background-color: #fff3e0'
            else:
                return 'background-color: #e8f5e9'
        except:
            return ''
    st.dataframe(
        display_df.style.map(color_matching, subset=['匹配系数']),
        use_container_width=True
    )
    
    st.markdown("---")
    
    # K-means 聚类结果散点图
    st.subheader("🗺️ K-means 四类区域聚类结果")
    fig = px.scatter(
        result_df, 
        x='resource_index', 
        y='burden_index',
        color='cluster_name',
        text='province',
        color_discrete_map={
            '高负担低资源': '#e74c3c',
            '高负担高资源': '#f39c12',
            '低负担低资源': '#3498db',
            '低负担高资源': '#2ecc71'
        },
        title='负担-资源聚类分布图',
        labels={
            'resource_index': '综合资源指数（越高越充足）',
            'burden_index': '综合负担指数（越高负担越重）'
        },
        hover_data=['province', 'matching_coef'],
        height=550
    )
    fig.update_traces(textposition='top center', marker=dict(size=12, opacity=0.8))
    # 添加参考线
    fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="负担中位数")
    fig.add_vline(x=0, line_dash="dash", line_color="gray", annotation_text="资源中位数")
    st.plotly_chart(fig, use_container_width=True)
    
    # 聚类统计
    st.subheader("📋 聚类统计")
    cluster_stats = result_df.groupby('cluster_name').size().reset_index(name='省份数量')
    cluster_stats['平均匹配系数'] = result_df.groupby('cluster_name')['matching_coef'].mean().round(3).values
    cluster_stats['平均负担指数'] = result_df.groupby('cluster_name')['burden_index'].mean().round(3).values
    cluster_stats['平均资源指数'] = result_df.groupby('cluster_name')['resource_index'].mean().round(3).values
    st.dataframe(cluster_stats, use_container_width=True)
    
    st.markdown("---")
    
    # 资源缺口分析 - 单个省份雷达图
    st.subheader("🎯 省份资源缺口分析")
    selected_province = st.selectbox(
        "选择省份查看资源缺口详情",
        sorted(result_df['province'].tolist())
    )
    
    if selected_province:
        prov_data = result_df[result_df['province'] == selected_province]
        cluster = prov_data['cluster_name'].iloc[0]
        mc = prov_data['matching_coef'].iloc[0]
        bi = prov_data['burden_index'].iloc[0]
        ri = prov_data['resource_index'].iloc[0]
        
        st.success(f"""
        **{selected_province} - 分类结果**: {cluster}  
        匹配系数: {mc:.3f} | 负担指数: {bi:.3f} | 资源指数: {ri:.3f}
        """)
        
        # 计算各项资源的标准化缺口（反转，越大越缺）
        latest_full = df[df['year'] == df['year'].max()]
        resource_vars = ['psychiatrists_per_100k', 'mental_institutions', 'mental_beds_per_10k', 'mental_health_budget']
        
        # 标准化：0-1，反转意味着越大越缺
        norm_data = prov_data.copy()
        for var in resource_vars:
            min_val = latest_full[var].min()
            max_val = latest_full[var].max()
            # 反转：原始值越小 → 缺口越大
            norm_data[f"{var}_gap"] = 1 - (prov_data[var] - min_val) / (max_val - min_val)
        
        var_names_gap = [f"{v}_gap" for v in resource_vars]
        radar_fig = create_radar_chart(norm_data, var_names_gap, f"{selected_province} 资源缺口雷达图")
        st.plotly_chart(radar_fig, use_container_width=True)
        
        # 短板分析
        st.subheader("🔍 资源短板分析")
        gap_scores = []
        for var, name in zip(resource_vars, ['精神科医师人数', '精神卫生机构数量', '床位密度', '心理健康经费']):
            gap_score = norm_data[f"{var}_gap"].iloc[0]
            gap_scores.append({
                '资源类型': name,
                '缺口得分': round(gap_score, 3),
                '缺口等级': '极重度' if gap_score > 0.75 else 
                           ('重度' if gap_score > 0.5 else 
                            ('中度' if gap_score > 0.25 else '轻度'))
            })
        gap_df = pd.DataFrame(gap_scores).sort_values('缺口得分', ascending=False)
        def gap_color(val):
            if '极重度' in str(val):
                return 'background-color: #e74c3c; color: white'
            elif '重度' in str(val):
                return 'background-color: #e67e22; color: white'
            elif '中度' in str(val):
                return 'background-color: #f1c40f'
            else:
                return 'background-color: #2ecc71; color: white'
        st.dataframe(gap_df.style.map(gap_color, subset=['缺口等级']), use_container_width=True)
        
        # 结论
        top_gap = gap_df.iloc[0]
        st.warning(f"""
        💡 **结论**：{selected_province} 最主要的短板是 **{top_gap['资源类型']}** ({top_gap['缺口等级']}缺口)， 
        建议优先补齐该短板。
        """)
    
    st.markdown("---")
    
    # 供需失衡报告导出
    st.subheader("📤 导出供需失衡报告")
    
    if st.button("🔄 生成并下载资源匹配报表"):
        # 创建Excel
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # 1. 总表
            export_full = result_df[[
                'province', 'region', 'cluster_name',
                'burden_index', 'resource_index', 'matching_coef',
                'psychiatrists_per_100k', 'mental_institutions',
                'mental_beds_per_10k', 'mental_health_budget'
            ]].copy()
            export_full.columns = [
                '省份', '区域', '分类', '负担指数', '资源指数', '匹配系数',
                '每10万人精神科医师', '机构数', '每万人床位', '经费(万元)'
            ]
            export_full.to_excel(writer, index=False, sheet_name='匹配系数总表')
            
            # 2. 按分类分表
            for cid in [0, 1, 2, 3]:
                name = ['高负担低资源', '高负担高资源', '低负担低资源', '低负担高资源'][cid]
                cdf = export_full[export_full['分类'] == name]
                if not cdf.empty:
                    cdf.to_excel(writer, index=False, sheet_name=name[:30])
            
            # 3. 高缺口省份表
            high_gap = export_full[export_full['匹配系数'] > 0]
            if not high_gap.empty:
                high_gap.to_excel(writer, index=False, sheet_name='高缺口省份')
        
        output.seek(0)
        b64 = base64.b64encode(output.read()).decode()
        href = f'<a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}" download="心理资源匹配系数报表.xlsx">📥 下载Excel报表</a>'
        st.markdown(href, unsafe_allow_html=True)
        
        st.success("""
        ✅ 报表生成完成！包含：
        1. 匹配系数总表
        2. 按四类分类分表
        3. 高缺口省份表
        可直接用于政策制定和财政倾斜依据。
        """)
    
    # 总结
    st.markdown("---")
    st.subheader("💡 核心发现总结")
    high_burden_low_resource = result_df[result_df['cluster_id'] == 0]
    if not high_burden_low_resource.empty:
        provinces = ', '.join(high_burden_low_resource['province'].tolist())
        st.error(f"""
        **⚠️ 高负担低资源省份需要优先关注** ({len(high_burden_low_resource)}个): 
        {provinces}
        这些省份心理疾病负担高，但资源投入相对不足，建议优先财政倾斜，加快补短板。
        """)
    
    low_burden_high_resource = result_df[result_df['cluster_id'] == 3]
    if not low_burden_high_resource.empty:
        provinces = ', '.join(low_burden_high_resource['province'].tolist())
        st.info(f"""
        **💡 低负担高资源省份可输出经验** ({len(low_burden_high_resource)}个):
        {provinces}
        这些省份负担较低但资源充足，可以作为示范区，输出精细化管理经验。
        """)
    
    st.caption("📊 基于最新年份数据计算，每年更新可跟踪资源匹配变化趋势")
'''
with open('resource_matching.py', 'w', encoding='utf-8') as f:
    f.write(resource_code)
print("✅ 已写入 resource_matching.py")
# 写入 README.md
readme_code = '''# 全国心理健康宏观治理决策支持平台
## 🎯 平台定位
面向**卫健管理部门、基层心理服务机构、高校 / 科研单位**，以宏观治理、区域决策、资源调配为核心，附带模拟式个人普惠服务入口。
## ✨ 核心功能
### 一、宏观趋势监测模块（核心）
- ✅ 全国 / 31 省份心理疾病负担可视化：展示2005–2024自杀死亡率、精神障碍患病率、DALYs 长期趋势
- ✅ 多维度图表展示：折线图、热力图、省际对比图、时间趋势图、地理热力图
- ✅ 时空特征分析：直观呈现心理疾病负担年度波动、长期变化、省际差异
- ✅ 数据查询：支持全国、分省份、分区域集群切换查询
### 二、区域风险预警模块（核心）
- ✅ 时序预测：ARIMA+LSTM 融合模型，预测未来 5–10 年心理疾病负担（支持降级适配）
- ✅ 风险识别：自动标注高风险省份、高风险时段
- ✅ 分级预警：设置正常 / 关注 / 预警 / 高危四级风险阈值，仪表盘直观展示
- ✅ 预警触发：预测值超阈值时，自动关联区域聚类结果，匹配差异化干预策略
### 三、资源匹配评估模块（核心）
- ✅ 匹配系数计算：心理疾病负担 / 医疗资源投入匹配系数，量化各省资源缺口
- ✅ 区域聚类划分：K-means 聚类为 4 类区域：高负担高资源 / 高负担低资源 / 低负担高资源 / 低负担低资源
- ✅ 资源缺口分析：明确各省缺人员、缺机构、缺经费等具体短板
- ✅ 供需失衡报告：输出资源匹配度报表，支撑财政倾斜依据
### 四、分类治理与干预策略模块（核心）
- ✅ 差异化策略生成：按 4 类区域自动输出定制化治理方案
  - 高负担低资源：优先增配基层心理服务、补人员缺口
  - 高负担高资源：优化资源效率、提升服务质量
  - 低负担低资源：重在预防、完善基础服务
  - 低负担高资源：提高服务利用率、精细化管理
- ✅ 干预体系构建："监测 — 预警 — 配置 — 干预" 闭环治理框架
- ✅ 报告导出：一键生成区域治理建议报告，直接用于政策制定
### 五、影响因素分析与决策支持模块（核心）
- ✅ 实证分析：双向固定效应模型，量化人均 GDP、老龄化率、卫生支出、失业率等影响强度
- ✅ 因素解读：明确经济发展、医疗投入降负担；老龄化加剧负担的核心结论
- ✅ 模型检验：单位根、稳健性检验，确保结果可靠
- ✅ 决策支撑：回归结果可视化，提供重点治理方向、资源倾斜依据、长期规划参考
### 六、普惠数字心理服务模拟模块（附带、非核心）
- ✅ 在线心理评估表单：面向个人的基础心理健康测评入口（PHQ-9+GAD-7简化版）
- ✅ 个性化干预方案生成：基于测评结果，输出定制化心理干预建议
- ✅ 明确标注为模拟页面，用于展示数字化服务潜力，非平台核心功能
## 🚀 系统特性
- **交互可视化**：Streamlit 框架 + Plotly 图表，响应式界面
- **性能保障**：单次查询响应 < 5 秒，缓存优化
- **数据管理**：多源数据整合、标准化、平衡面板数据结构
- **部署灵活**：支持本地运行、ModelWhale 平台一键部署、Docker 容器化、云端迁移
- **报告导出**：趋势图、预警表、资源匹配表、治理报告一键导出
## 📦 本地运行
### 1. 安装依赖
```bash
pip install -r requirements.txt
```
### 2. 生成数据（已预先生成）
```bash
python generate_data.py
```
### 3. 启动应用
```bash
streamlit run app.py
```
### 4. 打开浏览器访问
```
http://localhost:8501
```
## 🐳 Docker 部署
```bash
# 构建镜像
docker build -t mental-health-platform .
# 运行容器
docker run -p 8501:8501 mental-health-platform
```
然后访问 `http://localhost:8501`
## 📁 文件结构
```
.
├── app.py                 # 主应用入口
├── macro_trend_monitoring.py  # 宏观趋势监测模块
├── risk_warning.py        # 区域风险预警模块
├── resource_matching.py  # 资源匹配评估模块
├── governance_strategy.py # 分类治理策略模块
├── factor_analysis.py     # 影响因素分析模块
├── digital_service.py     # 普惠心理服务模拟模块
├── generate_data.py       # 模拟数据生成脚本
├── requirements.txt       # Python依赖
├── Dockerfile             # Docker配置
├── README.md              # 说明文档
└── data/
    └── mental_health_burden.csv  # 数据集
```
## 📊 数据结构
| 字段 | 说明 |
|------|------|
| province | 省份名称 |
| region | 区域（华北/东北/华东/华中/华南/西南/西北） |
| year | 年份 |
| suicide_rate | 自杀死亡率（每10万人） |
| prevalence | 精神障碍患病率（%） |
| daly | DALYs（伤残调整生命年，每10万人） |
| psychiatrists_per_100k | 每10万人精神科医师数 |
| mental_institutions | 精神卫生机构数 |
| mental_beds_per_10k | 每万人精神科床位数 |
| mental_health_budget | 心理健康经费投入（万元） |
| gdp_per_capita | 人均GDP（元） |
| aging_rate | 老龄化率（%） |
| health_expenditure | 卫生支出占GDP比重（%） |
| unemployment_rate | 失业率（%） |
## 🎯 使用场景
1. **卫健管理部门**：制定区域心理健康规划，资源调配决策，风险预警监测
2. **基层服务机构**：了解本地区负担特征，明确资源缺口，申请政策支持
3. **高校/科研单位**：开展心理健康政策研究，实证分析影响因素，检验研究假设
4. **政策制定**：基于数据生成治理报告，支撑科学决策
## 📄 许可证
本项目仅供学术研究和政策参考使用。
---
Generated by [AiPy](https://www.aipyaipy.com)
'''
with open('README.md', 'w', encoding='utf-8') as f:
    f.write(readme_code)
print("✅ 已写入 README.md")
print("\n🎉 所有缺失文件写入完成！")
utils.set_state(success=True)
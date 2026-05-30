"""
资源匹配评估模块
功能：
- 计算疾病负担与资源匹配系数
- K-means聚类分群
- 资源缺口分析
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
cluster_names = {
    0: '低负担-高资源',
    1: '低负担-低资源',
    2: '高负担-高资源',
    3: '高负担-低资源'
}
cluster_colors = {
    '低负担-高资源': '#28a745',
    '低负担-低资源': '#ffc107',
    '高负担-高资源': '#17a2b8',
    '高负担-低资源': '#dc3545'
}
def calculate_matching_coefficient(burden_score, resource_score):
    """计算匹配系数：系数越低匹配越差"""
    # 标准化后计算偏差
    return abs(burden_score - resource_score)
def render_resource_matching(df):
    st.subheader("⚖️ 资源匹配评估")
    st.markdown("分析各省份心理健康疾病负担与卫生资源配置的匹配程度")
    latest_year = df['year'].max()
    latest_df = df[df['year'] == latest_year].reset_index(drop=True)
    # 选择负担和资源指标
    col1, col2 = st.columns(2)
    with col1:
        burden_options = {
            'suicide_rate': '自杀死亡率',
            'prevalence': '患病率',
            'daly': 'DALYs负担'
        }
        burden_ind = st.selectbox("选择疾病负担指标", list(burden_options.keys()),
                                  format_func=lambda x: burden_options[x])
    with col2:
        resource_options = {
            'psychiatrists_per_100k': '精神科医师密度',
            'mental_beds_per_10k': '精神床位密度',
            'mental_health_budget': '心理健康经费'
        }
        resource_ind = st.selectbox("选择卫生资源指标", list(resource_options.keys()),
                                   format_func=lambda x: resource_options[x])
    st.markdown("---")
    # 标准化
    scaler = StandardScaler()
    burden_scaled = scaler.fit_transform(latest_df[[burden_ind]])
    resource_scaled = scaler.fit_transform(latest_df[[resource_ind]])
    # 资源负向标准化（资源越多越好，所以翻转）
    resource_scaled = -resource_scaled
    latest_df['burden_scaled'] = burden_scaled
    latest_df['resource_scaled'] = resource_scaled
    latest_df['matching_coef'] = latest_df.apply(
        lambda row: calculate_matching_coefficient(row['burden_scaled'], row['resource_scaled']),
        axis=1
    )
    # K-means聚类
    X = np.column_stack([burden_scaled, resource_scaled])
    kmeans = KMeans(n_clusters=4, random_state=42, n_init='auto')
    clusters = kmeans.fit_predict(X)
    # 根据质心调整聚类标签顺序以保证命名正确
    centers = kmeans.cluster_centers_
    # 重新映射：根据中心点位置判断归类
    new_clusters = []
    for c, center in enumerate(centers):
        b, r = center
        # b高(正)是高负担，r高(正)是高资源(因为我们做了翻转)
        if b < 0 and r > 0:
            mapping = 0
        elif b < 0 and r < 0:
            mapping = 1
        elif b > 0 and r > 0:
            mapping = 2
        else:
            mapping = 3
        new_clusters.append(mapping)
    # 应用映射
    final_clusters = [new_clusters[c] for c in clusters]
    latest_df['cluster'] = final_clusters
    latest_df['cluster_name'] = latest_df['cluster'].map(cluster_names)
    # 散点图展示聚类结果
    st.markdown("### 📊 负担-资源聚类分布图")
    fig = px.scatter(latest_df,
                     x='burden_scaled', y='resource_scaled',
                     color='cluster_name', color_discrete_map=cluster_colors,
                     hover_name='province', hover_data=['matching_coef', burden_ind, resource_ind],
                     text='province',
                     title=f'{latest_year}年 疾病负担 vs 卫生资源 K-means聚类 (k=4)',
                     labels={
                         'burden_scaled': f'标准化疾病负担 ({burden_options[burden_ind]})',
                         'resource_scaled': f'标准化卫生资源 (翻转后, {resource_options[resource_ind]})',
                         'cluster_name': '聚类类别'
                     },
                     template='plotly_white')
    fig.update_traces(textposition='top center')
    fig.update_layout(height=600)
    # 增加四象限分界线
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    fig.add_vline(x=0, line_dash="dash", line_color="gray")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("---")
    # 展示按聚类分组统计
    st.markdown("### 📋 聚类分组统计")
    cluster_stats = latest_df.groupby('cluster_name').agg({
        'province': 'count',
        'matching_coef': 'mean',
        burden_ind: 'mean',
        resource_ind: 'mean'
    }).rename(columns={'province': '省份数量', 'matching_coef': '平均匹配系数'}).round(2)
    st.dataframe(cluster_stats, use_container_width=True)
    st.markdown("---")
    # 匹配系数排序与高缺口省份
    st.markdown("### 🔍 资源缺口分析（匹配系数越低 → 缺口越大）")
    sorted_by_match = latest_df.sort_values('matching_coef', ascending=True)
    sorted_by_match['匹配评级'] = sorted_by_match['matching_coef'].apply(
        lambda x: '🔴 严重缺口' if x < 0.5 else ('🟡 中度缺口' if x < 1 else '🟢 匹配良好')
    )
    display_cols = ['province', 'cluster_name', 'matching_coef', '匹配评级', burden_ind, resource_ind]
    st.dataframe(sorted_by_match[display_cols].rename(columns={
        'province': '省份',
        'cluster_name': '聚类类别',
        'matching_coef': '匹配系数'
    }), use_container_width=True)
    # 下载分析结果
    st.markdown("---")
    csv = sorted_by_match.to_csv(index=False)
    st.download_button(
        label="📥 下载资源匹配分析结果CSV",
        data=csv,
        file_name=f'resource_matching_{latest_year}.csv',
        mime='text/csv'
    )
    # 解读
    with st.expander("📖 结果解读"):
        st.markdown("""
        **匹配系数说明：**
        - 匹配系数 = 标准化负担得分与标准化资源得分的绝对差值
        - 系数越接近 `0` → 负担与资源匹配程度越好
        - 系数越大 → 资源配置偏离疾病负担越大，缺口越严重
        **四象限说明：**
        | 象限 | 类别 | 策略方向 |
        |------|------|----------|
        | 左上 | 低负担-高资源 | 维持型配置，可适度优化 |
        | 左下 | 低负担-低资源 | 健康型，可维持 |
        | 右上 | 高负担-高资源 | 充足配置，持续监测 |
        | 右下 | 高负担-低资源 | **重点干预，加大资源投入** |
        > 提示：可以尝试不同的负担+资源指标组合，从多维度分析匹配情况
        """)
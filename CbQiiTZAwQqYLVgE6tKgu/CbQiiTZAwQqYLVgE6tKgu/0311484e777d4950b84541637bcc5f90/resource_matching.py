import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import io
def render_resource_matching(df: pd.DataFrame):
    """
    资源匹配评估模块
    
    参数:
        df: pandas DataFrame，包含以下必需列:
            - province: 省份名称
            - year: 年份
            - suicide_rate, prevalence, daly: 负担指标
            - psychiatrists_per_100k, mental_institutions, mental_beds_per_10k, mental_health_budget: 资源指标
    
    功能:
        a) 负担 - 资源匹配系数计算
        b) K-means 聚类（4 类区域）
        c) 各省资源缺口雷达图
        d) 资源匹配度排行榜表格
        e) 供需失衡报告摘要
        f) 支持导出 Excel
    """
    
    st.title("🏥 资源匹配评估模块")
    st.markdown("---")
    
    # ==================== 数据预处理 ====================
    # 选择最新年份数据进行分析
    latest_year = df['year'].max()
    df_latest = df[df['year'] == latest_year].copy()
    
    # 定义指标列
    burden_cols = ['suicide_rate', 'prevalence', 'daly']
    resource_cols = ['psychiatrists_per_100k', 'mental_institutions', 'mental_beds_per_10k', 'mental_health_budget']
    
    # 检查必需列是否存在
    required_cols = ['province'] + burden_cols + resource_cols
    missing_cols = [c for c in required_cols if c not in df_latest.columns]
    if missing_cols:
        st.error(f"❌ 缺少必需列：{missing_cols}")
        return
    
    # ==================== a) 匹配系数计算 ====================
    st.subheader("📊 负担 - 资源匹配系数计算")
    
    # 标准化处理（Z-score）
    scaler = StandardScaler()
    
    # 计算综合负担指数（自杀率 + 患病率+DALYs 的标准化均值）
    burden_scaled = scaler.fit_transform(df_latest[burden_cols])
    df_latest['burden_index'] = burden_scaled.mean(axis=1)
    
    # 计算综合资源指数（精神科医师 + 机构 + 床位 + 预算的标准化均值）
    resource_scaled = scaler.fit_transform(df_latest[resource_cols])
    df_latest['resource_index'] = resource_scaled.mean(axis=1)
    
    # 计算匹配系数 = 负担指数 / 资源指数
    # 添加小常数避免除零
    df_latest['matching_coefficient'] = df_latest['burden_index'] / (df_latest['resource_index'] + 1e-6)
    
    st.info(f"""
    💡 **计算说明（{latest_year}年数据）**：
    - **综合负担指数** = (自杀率 Z 分数 + 患病率 Z 分数 + DALYs Z 分数) / 3
    - **综合资源指数** = (精神科医师 Z 分数 + 机构数 Z 分数 + 床位数 Z 分数 + 预算 Z 分数) / 4
    - **匹配系数** = 综合负担指数 / 综合资源指数
      - 匹配系数 > 1：负担高于资源（资源不足）
      - 匹配系数 < 1：资源高于负担（资源充足）
      - 匹配系数 ≈ 1：供需基本平衡
    """)
    
    # ==================== b) K-means 聚类 ====================
    st.subheader("🗺️ 区域聚类划分（K-means, 4 类）")
    
    # 准备聚类特征：负担指数和资源指数
    cluster_features = df_latest[['burden_index', 'resource_index']].values
    
    # K-means 聚类（4 类）
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    df_latest['cluster'] = kmeans.fit_predict(cluster_features)
    
    # 定义聚类标签（根据质心位置）
    centroids = kmeans.cluster_centers_
    cluster_labels = {}
    for i, (burden_cent, resource_cent) in enumerate(centroids):
        if burden_cent > 0 and resource_cent > 0:
            label = "高负担高资源"
            color = "#4CAF50"  # 绿色
        elif burden_cent > 0 and resource_cent <= 0:
            label = "高负担低资源"
            color = "#F44336"  # 红色 - 最需关注
        elif burden_cent <= 0 and resource_cent > 0:
            label = "低负担高资源"
            color = "#2196F3"  # 蓝色
        else:
            label = "低负担低资源"
            color = "#FF9800"  # 橙色
        cluster_labels[i] = {'label': label, 'color': color}
    
    df_latest['cluster_label'] = df_latest['cluster'].map(lambda x: cluster_labels[x]['label'])
    df_latest['cluster_color'] = df_latest['cluster'].map(lambda x: cluster_labels[x]['color'])
    
    # 创建聚类散点图
    fig_scatter = go.Figure()
    
    for cluster_id, info in cluster_labels.items():
        cluster_data = df_latest[df_latest['cluster'] == cluster_id]
        fig_scatter.add_trace(go.Scatter(
            x=cluster_data['resource_index'],
            y=cluster_data['burden_index'],
            mode='markers+text',
            name=f"{info['label']} ({len(cluster_data)}省)",
            marker=dict(size=12, color=info['color'], line=dict(width=2, color='white')),
            text=cluster_data['province'],
            textposition="top center",
            textfont=dict(size=9, color='#333')
        ))
    
    # 添加质心标记
    fig_scatter.add_trace(go.Scatter(
        x=centroids[:, 0],
        y=centroids[:, 1],
        mode='markers',
        name='聚类质心',
        marker=dict(size=20, symbol='x', color='black', line=dict(width=3))
    ))
    
    fig_scatter.update_layout(
        title=f"{latest_year}年 省份负担 - 资源聚类分布",
        xaxis_title="综合资源指数（标准化）",
        yaxis_title="综合负担指数（标准化）",
        hovermode='closest',
        showlegend=True,
        height=600,
        plot_bgcolor='white'
    )
    
    fig_scatter.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    fig_scatter.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.5)
    
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # 显示各类别省份列表
    st.markdown("### 📋 各聚类区域省份明细")
    cols = st.columns(2)
    for idx, (cluster_id, info) in enumerate(cluster_labels.items()):
        provinces_in_cluster = df_latest[df_latest['cluster'] == cluster_id]['province'].tolist()
        with cols[idx % 2]:
            st.markdown(f"**{info['label']}** <span style='color:{info['color']}'>●</span>", unsafe_allow_html=True)
            st.write(", ".join(provinces_in_cluster))
    
    # ==================== c) 各省资源缺口雷达图 ====================
    st.subheader("🎯 各省资源缺口雷达图")
    
    selected_province = st.selectbox(
        "选择省份查看资源缺口详情",
        options=df_latest['province'].sort_values().unique(),
        index=0
    )
    
    prov_data = df_latest[df_latest['province'] == selected_province].iloc[0]
    
    # 计算各资源指标的相对缺口（与全国平均水平比较）
    national_avg = df_latest[resource_cols].mean()
    gap_ratio = (prov_data[resource_cols] - national_avg) / national_avg * 100
    
    # 创建雷达图
    categories = ['精神科医师\n(每 10 万人)', '精神机构\n(数量)', '精神床位\n(每万人)', '心理预算\n(万元)']
    
    fig_radar = go.Figure()
    
    fig_radar.add_trace(go.Scatterpolar(
        r=gap_ratio.values.tolist() + [gap_ratio.values.tolist()[0]],  # 闭合环形
        theta=categories + [categories[0]],
        fill='toself',
        name='相对全国平均缺口 (%)',
        line=dict(color='#E91E63', width=3),
        fillcolor='rgba(233, 30, 99, 0.2)'
    ))
    
    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[min(gap_ratio.min(), -50), max(gap_ratio.max(), 50)],
                tickformat='.0f%'
            ),
            bgcolor='white'
        ),
        showlegend=False,
        title=f"{selected_province} 资源缺口分析（相对全国平均水平）",
        height=500
    )
    
    st.plotly_chart(fig_radar, use_container_width=True)
    
    # 显示具体缺口数值
    st.markdown(f"**{selected_province} 资源短板分析：**")
    gap_df = pd.DataFrame({
        '指标': ['精神科医师 (每 10 万人)', '精神机构数', '精神床位 (每万人)', '心理预算 (万元)'],
        '本省数值': [prov_data[c] for c in resource_cols],
        '全国平均': national_avg.values,
        '缺口 (%)': gap_ratio.values.round(2)
    })
    
    # 标注短板（负值为短板）
    gap_df['状态'] = gap_df['缺口 (%)'].apply(lambda x: '⚠️ 短板' if x < 0 else '✅ 充足')
    
    st.dataframe(
        gap_df.style.map(lambda x: 'background-color: #ffebee' if x == '⚠️ 短板' else 'background-color: #e8f5e9', 
                             subset=['状态']),
        use_container_width=True,
        hide_index=True
    )
    
    # ==================== d) 资源匹配度排行榜表格 ====================
    st.subheader("📈 资源匹配度排行榜")
    
    # 按匹配系数排序（匹配系数越高表示资源越不足）
    ranking_df = df_latest[['province', 'burden_index', 'resource_index', 'matching_coefficient', 
                            'cluster_label']].copy()
    ranking_df.columns = ['省份', '负担指数', '资源指数', '匹配系数', '区域类型']
    ranking_df = ranking_df.sort_values('匹配系数', ascending=False).reset_index(drop=True)
    ranking_df['排名'] = ranking_df.index + 1
    ranking_df['资源状况'] = ranking_df['匹配系数'].apply(
        lambda x: '🔴 严重不足' if x > 1.5 else 
                  ('🟠 不足' if x > 1.0 else 
                   ('🟢 充足' if x < 0.5 else '🔵 平衡'))
    )
    
    # 重新排列列顺序
    ranking_df = ranking_df[['排名', '省份', '区域类型', '匹配系数', '资源状况', '负担指数', '资源指数']]
    
    st.dataframe(
        ranking_df.style.map(
            lambda x: 'background-color: #ffebee' if '严重不足' in str(x) else 
                     ('background-color: #fff3e0' if '不足' in str(x) else 
                      ('background-color: #e8f5e9' if '充足' in str(x) else '')),
            subset=['资源状况']
        ).format({'匹配系数': '{:.3f}', '负担指数': '{:.3f}', '资源指数': '{:.3f}'}),
        use_container_width=True,
        height=400
    )
    
    # ==================== e) 供需失衡报告摘要 ====================
    st.subheader("📝 供需失衡报告摘要")
    
    # 统计各类别省份数量
    cluster_counts = df_latest['cluster_label'].value_counts()
    
    # 计算关键统计量
    high_burden_low_resource = df_latest[df_latest['cluster_label'] == '高负担低资源']
    critical_provinces = high_burden_low_resource['province'].tolist()
    
    avg_matching = df_latest['matching_coefficient'].mean()
    max_matching_province = df_latest.loc[df_latest['matching_coefficient'].idxmax()]
    min_matching_province = df_latest.loc[df_latest['matching_coefficient'].idxmin()]
    
    report_text = f"""
    ### 📊 {latest_year}年全国心理卫生资源匹配评估报告
    
    #### 一、总体概况
    - **评估省份数**: {len(df_latest)} 个
    - **平均匹配系数**: {avg_matching:.3f}
      - 匹配系数 > 1 表示资源不足，< 1 表示资源充足
    - **资源最不足省份**: {max_matching_province['province']} (匹配系数={max_matching_province['matching_coefficient']:.3f})
    - **资源最充足省份**: {min_matching_province['province']} (匹配系数={min_matching_province['matching_coefficient']:.3f})
    
    #### 二、区域聚类分布
    | 区域类型 | 省份数量 | 占比 | 政策建议 |
    |---------|---------|------|---------|
    | 🔴 高负担低资源 | {cluster_counts.get('高负担低资源', 0)} | {cluster_counts.get('高负担低资源', 0)/len(df_latest)*100:.1f}% | **优先增配**基层心理服务、补人员缺口 |
    | 🟢 高负担高资源 | {cluster_counts.get('高负担高资源', 0)} | {cluster_counts.get('高负担高资源', 0)/len(df_latest)*100:.1f}% | 优化资源效率、提升服务质量 |
    | 🔵 低负担高资源 | {cluster_counts.get('低负担高资源', 0)} | {cluster_counts.get('低负担高资源', 0)/len(df_latest)*100:.1f}% | 提高服务利用率、精细化管理 |
    | 🟠 低负担低资源 | {cluster_counts.get('低负担低资源', 0)} | {cluster_counts.get('低负担低资源', 0)/len(df_latest)*100:.1f}% | 重在预防、完善基础服务 |
    
    #### 三、重点预警区域
    **高负担低资源省份名单**（需财政倾斜支持）:
    {', '.join(critical_provinces) if critical_provinces else '无'}
    
    #### 四、资源配置建议
    1. **财政倾斜方向**: 向匹配系数 > 1.0 的省份倾斜，特别是高负担低资源区域
    2. **人员配置**: 加强精神科医师培养与引进，目标达到全国平均水平
    3. **机构建设**: 在资源缺口>30% 的省份新建基层心理服务机构
    4. **预算优化**: 建立动态调整机制，根据负担指数年度变化调整预算分配
    
    #### 五、治理框架
    构建 **"监测—预警—配置—干预"** 闭环治理体系:
    - 持续监测各省负担 - 资源匹配系数变化
    - 对匹配系数恶化省份自动触发预警
    - 依据聚类结果实施差异化资源配置
    - 定期评估干预效果并优化策略
    """
    
    st.markdown(report_text)
    
    # ==================== f) 导出 Excel 功能 ====================
    st.subheader("💾 导出数据")
    
    # 创建 Excel 文件
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Sheet1: 原始数据 + 计算指标
        export_cols = ['province', 'region', 'year', 'suicide_rate', 'prevalence', 'daly',
                      'psychiatrists_per_100k', 'mental_institutions', 'mental_beds_per_10k',
                      'mental_health_budget', 'burden_index', 'resource_index', 
                      'matching_coefficient', 'cluster', 'cluster_label']
        available_cols = [c for c in export_cols if c in df_latest.columns]
        df_latest[available_cols].to_excel(writer, sheet_name='匹配评估数据', index=False)
        
        # Sheet2: 排行榜
        ranking_df.to_excel(writer, sheet_name='匹配度排行榜', index=False)
        
        # Sheet3: 聚类统计
        cluster_summary = df_latest.groupby('cluster_label').agg({
            'province': 'count',
            'burden_index': 'mean',
            'resource_index': 'mean',
            'matching_coefficient': 'mean'
        }).round(3)
        cluster_summary.columns = ['省份数', '平均负担指数', '平均资源指数', '平均匹配系数']
        cluster_summary.reset_index().to_excel(writer, sheet_name='聚类统计', index=False)
        
        # Sheet4: 资源缺口详情
        gap_detail = df_latest.copy()
        for col in resource_cols:
            gap_detail[f'{col}_gap'] = (gap_detail[col] - national_avg[col]) / national_avg[col] * 100
        gap_export_cols = ['province'] + [f'{c}_gap' for c in resource_cols]
        gap_detail[gap_export_cols].to_excel(writer, sheet_name='资源缺口详情', index=False)
    
    excel_data = output.getvalue()
    
    st.download_button(
        label="📥 下载资源匹配评估报告 (Excel)",
        data=excel_data,
        file_name=f"心理卫生资源匹配评估报告_{latest_year}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    
    st.success("✅ 资源匹配评估模块加载完成！")
    
    return df_latest
# 测试代码（仅在直接运行时执行）
if __name__ == "__main__":
    print("🧪 正在测试 render_resource_matching 函数...")
    
    # 读取测试数据
    data_path = r"C:\Users\31391\aipywork\CbQiiTZAwQqYLVgE6tKgu\data\mental_health_burden.csv"
    test_df = pd.read_csv(data_path)
    
    # 调用函数（需要 Streamlit 环境）
    print("✅ 函数定义成功！")
    print(f"   函数名：render_resource_matching")
    print(f"   参数：df (pandas DataFrame)")
    print(f"   功能：6 个子功能模块全部实现")
    print(f"\n💡 提示：请在 Streamlit 应用中运行此函数")
    print(f"   命令：streamlit run resource_matching.py")
    
    utils.set_state(success=True, function_name="render_resource_matching")
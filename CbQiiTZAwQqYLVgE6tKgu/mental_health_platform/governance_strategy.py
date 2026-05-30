"""
分类治理策略模块
功能：
- 根据聚类分类提供差异化干预策略
- 生成治理报告
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from io import BytesIO
from markdown_pdf import MarkdownPdf, Section
base_strategies = {
    '低负担-高资源': """
### 策略：维持优化型
- **方向**: 维持现有投入规模，聚焦服务质量提升
- **优先任务**:
  1. 优化资源结构，向心理健康科普和早期筛查倾斜
  2. 提升基层心理咨询服务可及性
  3. 建立常态化监测网络，跟踪负担变化
  4. 探索数字化服务新模式
- **资源配置建议**: 保持现有投入强度，适度增加健康教育经费比例
""",
    '低负担-低资源': """
### 策略：健康维持型
- **方向**: 低负担背景下保障基本服务可及性
- **优先任务**:
  1. 完善基层精神卫生服务网点建设
  2. 培训基层医务人员基本识别和干预技能
  3. 重点关注老年人、青少年等高危群体
  4. 建立上级医院双向转诊绿色通道
- **资源配置建议**: 稳步增加资源投入，优先补网点短板
""",
    '高负担-高资源': """
### 策略：精细管理型
- **方向**: 高负担背景下精细化管理，提升治疗效果
- **优先任务**:
  1. 加强重症精神疾病患者管理与治疗
  2. 推进分级诊疗，优化资源利用效率
  3. 开展高发疾病流行病学调查
  4. 加强科研投入，探索适宜干预技术
- **资源配置建议**: 保持高强度投入，重点投向诊疗能力提升与科研
""",
    '高负担-低资源': """
### 策略：重点攻坚型
- **方向**: 高负担-低资源缺口区域，需要重点攻坚
- **优先任务**:
  1. ****加大财政投入倾斜力度，补足资源短板**
  2. 建立上级医院对口支援机制
  3. 优先解决精神科医师短缺问题（人才引进+培训）
  4. 开展区域性综合干预试点，总结经验推广
  5. 将心理健康纳入地方政府民生工程考核
- **资源配置建议**: 大幅增加投入，3-5年内逐步缩小资源缺口
"""
}
def generate_report(prov_name, cluster_name, stats):
    """生成治理策略报告Markdown"""
    report = f"""# {prov_name} 心理健康分类治理策略报告
## 基本信息
- 省份: **{prov_name}**
- 分类: **{cluster_name}**
## 指标数据
| 指标 | 数值 |
|------|------|
"""
    for k, v in stats.items():
        report += f"| {k} | {v} |\n"
    report += f"""
## 治理策略
{base_strategies[cluster_name]}
---
*报告由全国心理健康宏观治理决策支持平台自动生成*
"""
    return report
def render_governance_strategy(df):
    st.subheader("📋 分类治理策略")
    st.markdown("基于负担-资源聚类结果，为不同类型区域生成差异化治理策略")
    latest_year = df['year'].max()
    latest_df = df[df['year'] == latest_year].reset_index(drop=True)
    # 重新做聚类（复用资源匹配模块逻辑）
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    burden_ind = 'daly'
    resource_ind = 'psychiatrists_per_100k'
    scaler = StandardScaler()
    burden_scaled = scaler.fit_transform(latest_df[[burden_ind]])
    resource_scaled = scaler.fit_transform(latest_df[[resource_ind]])
    resource_scaled = -resource_scaled  # 翻转，资源越好得分越高
    X = np.column_stack([burden_scaled, resource_scaled])
    kmeans = KMeans(n_clusters=4, random_state=42, n_init='auto')
    clusters = kmeans.fit_predict(X)
    centers = kmeans.cluster_centers_
    new_clusters = []
    cluster_names = {0: '低负担-高资源', 1: '低负担-低资源', 2: '高负担-高资源', 3: '高负担-低资源'}
    cluster_colors = {
        '低负担-高资源': '#28a745',
        '低负担-低资源': '#ffc107',
        '高负担-高资源': '#17a2b8',
        '高负担-低资源': '#dc3545'
    }
    for c, center in enumerate(centers):
        b, r = center
        if b < 0 and r > 0:
            mapping = 0
        elif b < 0 and r < 0:
            mapping = 1
        elif b > 0 and r > 0:
            mapping = 2
        else:
            mapping = 3
        new_clusters.append(mapping)
    final_clusters = [new_clusters[c] for c in clusters]
    latest_df['cluster'] = final_clusters
    latest_df['cluster_name'] = latest_df['cluster'].map(cluster_names)
    # 展示治理循环图
    st.markdown("### 🔄 宏观心理健康治理闭环逻辑")
    fig_cycle = go.Figure()
    nodes = [
        (0, 4, "监测"),
        (1, 4, "预警"),
        (2, 3, "匹配"),
        (1, 2, "干预"),
        (0, 2, "评估"),
    ]
    labels = [n[2] for n in nodes]
    for x, y, label in nodes:
        fig_cycle.add_trace(go.Scatter(
            x=[x], y=[y], mode='markers+text',
            marker=dict(size=40, color='#1f77b4'),
            text=[label], textposition='middle center',
            name=label
        ))
    for x, y, label in nodes:
        next_x = (x + 1) % 4
        next_y = (y + 1) % 5
        if x < 4:
            next_x = x + 1
            next_y = y + 1
            fig_cycle.add_annotation(
                x=x, y=y, ax=next_x, ay=next_y,
                arrowhead=2, arrowsize=1, showarrow=True,
                xref='x', yref='y'
            )
    # 闭环
    fig_cycle.add_annotation(
        x=4, y=4, ax=0, ay=0,
        arrowhead=2, arrowsize=1, showarrow=True,
        xref='x', yref='y', text='',
        axref='x', ayref='y'
    )
    fig_cycle.update_layout(
        xaxis=dict(range=[-0.5, 5], showticklabels=False, title=''),
        yaxis=dict(range=[-0.5, 5], showticklabels=False, title=''),
        height=450, title='闭环治理循环',
        showlegend=False
    )
    st.plotly_chart(fig_cycle, use_container_width=True)
    st.markdown("---")
    # 选择省份查看策略
    st.markdown("### 🎯 省份治理策略查询")
    provinces = sorted(latest_df['province'].unique())
    selected_prov = st.selectbox("选择省份生成策略", provinces)
    row = latest_df[latest_df['province'] == selected_prov].iloc[0]
    cname = row['cluster_name']
    st.markdown(f"""
    ---
    ## 📄 {selected_prov} - {cname} 治理策略
    """)
    st.markdown(base_strategies[cname])
    st.markdown("---")
    st.subheader("📥 导出治理报告")
    stats = {
        "自杀死亡率": f"{row['suicide_rate']:.2f} /10万",
        "患病率": f"{row['prevalence']:.2f} %",
        "DALYs": f"{row['daly']:.0f} /10万",
        "精神科医师密度": f"{row['psychiatrists_per_100k']:.2f} /10万",
        "聚类分类": cname
    }
    report_md = generate_report(selected_prov, cname, stats)
    st.markdown("#### 报告预览")
    st.code(report_md)
    # 导出MD
    st.download_button(
        "📄 下载Markdown报告",
        data=report_md,
        file_name=f"{selected_prov}_治理策略报告.md",
        mime="text/markdown"
    )
    # 各类概览统计
    st.markdown("---")
    st.subheader("📊 各类型省份概览")
    count_by_cluster = latest_df.groupby('cluster_name')['province'].count().reset_index()
    count_by_cluster.columns = ['类型', '省份数量']
    st.dataframe(count_by_cluster, use_container_width=True)
    for cname in cluster_names.values():
        with st.expander(f"👉 {cname} 省份列表"):
            prov_list = latest_df[latest_df['cluster_name'] == cname]['province'].tolist()
            st.write(", ".join(prov_list))
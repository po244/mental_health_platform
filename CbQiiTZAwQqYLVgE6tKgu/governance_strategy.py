"""
分类治理策略模块
功能：差异化策略、生成治理报告
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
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
  1. **加大财政投入倾斜力度，补足资源短板**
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
    
    # 使用中位数划分四类区域（严格按数据分类）
    burden_ind = 'daly'
    resource_ind = 'psychiatrists_per_100k'
    
    # 计算中位数作为划分阈值
    burden_median = latest_df[burden_ind].median()
    resource_median = latest_df[resource_ind].median()
    
    # 根据中位数划分四类：高/低负担 × 高/低资源
    def classify(row):
        burden_high = row[burden_ind] >= burden_median
        resource_high = row[resource_ind] >= resource_median
        if not burden_high and resource_high:
            return 0  # 低负担-高资源
        elif not burden_high and not resource_high:
            return 1  # 低负担-低资源
        elif burden_high and resource_high:
            return 2  # 高负担-高资源
        else:
            return 3  # 高负担-低资源
    
    final_clusters = latest_df.apply(classify, axis=1)
    
    cluster_names = {0: '低负担-高资源', 1: '低负担-低资源', 2: '高负担-高资源', 3: '高负担-低资源'}
    cluster_colors = {
        '低负担-高资源': '#28a745',
        '低负担-低资源': '#ffc107',
        '高负担-高资源': '#17a2b8',
        '高负担-低资源': '#dc3545'
    }
    
    latest_df['cluster'] = final_clusters
    latest_df['cluster_name'] = latest_df['cluster'].map(cluster_names)
    
    # 闭环图
    st.markdown("### 🔄 宏观心理健康治理闭环逻辑")
    fig_cycle = go.Figure()
    
    # 重新设计节点位置，形成环形闭环
    # 监测 → 预警 → 匹配 → 干预 → 评估 → 监测
    nodes = [
        (0, 2, "监测"),
        (1, 3, "预警"),
        (2, 3, "匹配"),
        (3, 2, "干预"),
        (2, 1, "评估"),
    ]
    
    for x, y, label in nodes:
        fig_cycle.add_trace(go.Scatter(
            x=[x], y=[y], mode='markers+text',
            marker=dict(size=45, color='#1f77b4'),
            text=[label], textposition='middle center',
            name=label,
            textfont=dict(color='white', size=14, weight='bold')
        ))
    
    # 添加正确的箭头连接
    # 监测(0,2) → 预警(1,3)
    fig_cycle.add_annotation(
        x=0, y=2, ax=1, ay=3,
        arrowhead=2, arrowsize=1, showarrow=True,
        xref='x', yref='y', axref='x', ayref='y',
        arrowcolor='#666', arrowwidth=2
    )
    
    # 预警(1,3) → 匹配(2,3)
    fig_cycle.add_annotation(
        x=1, y=3, ax=2, ay=3,
        arrowhead=2, arrowsize=1, showarrow=True,
        xref='x', yref='y', axref='x', ayref='y',
        arrowcolor='#666', arrowwidth=2
    )
    
    # 匹配(2,3) → 干预(3,2)
    fig_cycle.add_annotation(
        x=2, y=3, ax=3, ay=2,
        arrowhead=2, arrowsize=1, showarrow=True,
        xref='x', yref='y', axref='x', ayref='y',
        arrowcolor='#666', arrowwidth=2
    )
    
    # 干预(3,2) → 评估(2,1)
    fig_cycle.add_annotation(
        x=3, y=2, ax=2, ay=1,
        arrowhead=2, arrowsize=1, showarrow=True,
        xref='x', yref='y', axref='x', ayref='y',
        arrowcolor='#666', arrowwidth=2
    )
    
    # 评估(2,1) → 监测(0,2) - 闭环
    fig_cycle.add_annotation(
        x=2, y=1, ax=0, ay=2,
        arrowhead=2, arrowsize=1, showarrow=True,
        xref='x', yref='y', axref='x', ayref='y',
        arrowcolor='#666', arrowwidth=2
    )
    
    fig_cycle.update_layout(
        xaxis=dict(range=[-0.5, 3.5], showticklabels=False, title=''),
        yaxis=dict(range=[0.5, 3.5], showticklabels=False, title=''),
        height=400, title='闭环治理循环',
        showlegend=False,
        plot_bgcolor='white'
    )
    st.plotly_chart(fig_cycle, use_container_width=True)
    
    st.markdown("---")
    
    # 省份查询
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
    st.download_button(
        "📄 下载Markdown报告",
        data=report_md,
        file_name=f"{selected_prov}_治理策略报告.md",
        mime="text/markdown"
    )
    
    # 概览
    st.markdown("---")
    st.subheader("📊 各类型省份概览")
    count_by_cluster = latest_df.groupby('cluster_name')['province'].count().reset_index()
    count_by_cluster.columns = ['类型', '省份数量']
    st.dataframe(count_by_cluster, use_container_width=True)
    
    for cname in cluster_names.values():
        with st.expander(f"👉 {cname} 省份列表"):
            prov_list = latest_df[latest_df['cluster_name'] == cname]['province'].tolist()
            st.write(", ".join(prov_list))
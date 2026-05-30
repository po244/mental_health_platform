content = '''"""
宏观趋势监测模块
功能：全国/省域时间趋势可视化、区域对比、地理热力图展示
"""
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
def render_macro_trend_monitoring(df):
    """宏观趋势监测模块主渲染函数"""
    st.markdown('<h2 class="sub-header">📈 宏观趋势监测</h2>', unsafe_allow_html=True)
    
    # 侧边栏选择
    analysis_level = st.radio(
        "选择分析层级",
        ["全国整体趋势", "分省份趋势", "区域对比分析"],
        horizontal=True
    )
    
    if analysis_level == "全国整体趋势":
        render_national_trend(df)
    elif analysis_level == "分省份趋势":
        render_province_trend(df)
    else:
        render_region_comparison(df)
def render_national_trend(df):
    """全国整体时间趋势"""
    st.subheader("🇨🇳 全国整体心理疾病负担趋势 (2005-2024)")
    
    # 计算全国年均
    national_df = df.groupby('year').agg({
        'suicide_rate': 'mean',
        'prevalence': 'mean', 
        'daly': 'mean'
    }).reset_index()
    
    # 多行子图展示三个指标
    fig = make_subplots(
        rows=3, cols=1,
        subplot_titles=(
            '自杀死亡率 (每10万人)', 
            '精神障碍患病率 (%)', 
            'DALYs (伤残调整生命年/10万人)'
        ),
        shared_xaxes=True,
        vertical_spacing=0.12
    )
    
    # 自杀死亡率
    fig.add_trace(
        go.Scatter(
            x=national_df['year'], y=national_df['suicide_rate'],
            mode='lines+markers',
            line=dict(color='#e74c3c', width=3),
            name='自杀死亡率'
        ),
        row=1, col=1
    )
    
    # 患病率
    fig.add_trace(
        go.Scatter(
            x=national_df['year'], y=national_df['prevalence'],
            mode='lines+markers',
            line=dict(color='#3498db', width=3),
            name='患病率'
        ),
        row=2, col=1
    )
    
    # DALYs
    fig.add_trace(
        go.Scatter(
            x=national_df['year'], y=national_df['daly'],
            mode='lines+markers',
            line=dict(color='#9b59b6', width=3),
            name='DALYs'
        ),
        row=3, col=1
    )
    
    fig.update_layout(
        height=700,
        title_text="全国心理健康负担长期趋势",
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # 关键发现解读
    start_year = national_df.iloc[0]
    end_year = national_df.iloc[-1]
    
    change_suicide = ((end_year['suicide_rate'] - start_year['suicide_rate']) / start_year['suicide_rate'] * 100)
    change_prev = ((end_year['prevalence'] - start_year['prevalence']) / start_year['prevalence'] * 100)
    
    st.info(f"""
    💡 **趋势解读**：
    - 自杀死亡率：{start_year['suicide_rate']:.2f} → {end_year['suicide_rate']:.2f} (变化 {change_suicide:+.1f}%)
    - 患病率：{start_year['prevalence']:.2f}% → {end_year['prevalence']:.2f}% (变化 {change_prev:+.1f}%)
    - DALYs：{start_year['daly']:.0f} → {end_year['daly']:.0f}
    随时间推移，患病率持续上升，反映心理健康需求逐年增加。
    """)
    
    # 数据表格导出
    st.subheader("📊 全国年度数据")
    display_national = national_df.copy()
    display_national.columns = ['年份', '自杀死亡率(每10万)', '患病率(%)', 'DALYs(每10万)']
    st.dataframe(display_national.round(2), use_container_width=True)
def render_province_trend(df):
    """分省份趋势展示"""
    st.subheader("🏞️ 分省份心理疾病负担趋势")
    
    provinces = sorted(df['province'].unique().tolist())
    selected_province = st.selectbox("选择省份", provinces)
    
    prov_df = df[df['province'] == selected_province]
    
    # 选择指标
    indicator = st.selectbox(
        "选择指标",
        [
            ('suicide_rate', '自杀死亡率(每10万人)', 'suicide_rate'),
            ('prevalence', '精神障碍患病率(%)', 'prevalence'),
            ('daly', 'DALYs(每10万人)', 'daly')
        ],
        format_func=lambda x: x[1]
    )
    col_name, col_name_cn, _ = indicator
    
    # 折线图
    fig = px.line(
        prov_df,
        x='year',
        y=col_name,
        title=f"{selected_province} {col_name_cn} 趋势 (2005-2024)",
        markers=True,
        labels={col_name: col_name_cn, 'year': '年份'},
        height=450
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=6))
    st.plotly_chart(fig, use_container_width=True)
    
    # 年度增长率
    st.subheader("📉 年度变化率")
    prov_df_sorted = prov_df.sort_values('year')
    prov_df_sorted['yearly_change_pct'] = prov_df_sorted[col_name].pct_change() * 100
    
    fig_bar = px.bar(
        prov_df_sorted.iloc[1:],
        x='year',
        y='yearly_change_pct',
        title=f"{selected_province} {col_name_cn} 年度变化率 (%)",
        labels={'yearly_change_pct': '变化率 (%)', 'year': '年份'},
        color='yearly_change_pct',
        color_continuous_scale=['green', 'white', 'red'],
        height=400
    )
    st.plotly_chart(fig_bar, use_container_width=True)
    
    # 基础统计
    st.subheader("📋 描述统计")
    desc = prov_df[col_name].describe().round(2)
    st.table(pd.DataFrame({col_name_cn: desc}))
def render_region_comparison(df):
    """区域/地理热力图对比"""
    st.subheader("🌍 区域集群对比分析")
    
    latest_year = df['year'].max()
    latest_df = df[df['year'] == latest_year]
    
    # 区域平均对比柱状图
    region_avg = latest_df.groupby('region').agg({
        'suicide_rate': 'mean',
        'prevalence': 'mean',
        'daly': 'mean'
    }).reset_index().sort_values('prevalence', ascending=False)
    
    # 选择比较指标
    compare_metric = st.selectbox(
        "选择对比指标",
        [
            ('prevalence', '患病率 (%)'),
            ('suicide_rate', '自杀死亡率 (每10万人)'),
            ('daly', 'DALYs (每10万人)')
        ],
        format_func=lambda x: x[1]
    )
    col, name = compare_metric
    
    fig = px.bar(
        region_avg,
        x='region',
        y=col,
        color=col,
        color_continuous_scale='Reds',
        title=f"七大区域 {name} 对比 ({latest_year}年)",
        labels={'region': '区域', col: name},
        text_auto='.2f',
        height=450
    )
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # 最新年份各省份热力图数据展示
    st.subheader("🗺️ 各省负担热力图分布")
    
    metric_options = [
        ('suicide_rate', '自杀死亡率', '每10万人'),
        ('prevalence', '患病率', '%'),
        ('daly', 'DALYs', '每10万人'),
        ('psychiatrists_per_100k', '精神科医师', '每10万人'),
        ('mental_beds_per_10k', '床位', '每万人')
    ]
    
    selected_metric = st.selectbox(
        "选择要展示的指标",
        metric_options,
        format_func=lambda x: f"{x[1]} ({x[2]})"
    )
    sel_col, sel_name, sel_unit = selected_metric
    
    # 横向排序热力图（表格热图）
    latest_sorted = latest_df.sort_values(sel_col, ascending=False)
    pivot_data = latest_sorted[['province', sel_col]].copy()
    pivot_data = pivot_data.set_index('province')
    
    fig = px.imshow(
        pivot_data.T,
        aspect='auto',
        color_continuous_scale='RdYlBu_r',
        title=f"{sel_name} 各省分布 ({latest_year}年)",
        height=350
    )
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(fig, use_container_width=True)
    
    # 前5名高负担省份
    top5 = latest_sorted.head(5)
    bottom5 = latest_sorted.tail(5)
    
    col1, col2 = st.columns(2)
    with col1:
        st.warning(f"**🔴 负担最高的5个省份 ({sel_name})**")
        for i, row in enumerate(top5.iterrows(), 1):
            p = row[1]['province']
            v = row[1][sel_col]
            st.write(f"{i}. {p}: {v:.2f} {sel_unit}")
    
    with col2:
        st.success(f"**🟢 负担最低的5个省份 ({sel_name})**")
        for i, row in enumerate(bottom5.iterrows(), 1):
            p = row[1]['province']
            v = row[1][sel_col]
            st.write(f"{i}. {p}: {v:.2f} {sel_unit}")
    
    st.markdown("---")
    
    # 年度标准差变化（省际差异变化）
    st.subheader("📊 省际差异变化趋势")
    year_std = df.groupby('year')[sel_col].std().reset_index()
    fig_std = px.line(
        year_std,
        x='year',
        y=sel_col,
        title=f"{sel_name} 省际差异 (标准差) 变化趋势",
        markers=True,
        labels={sel_col: '标准差 (省际差异)', 'year': '年份'},
        height=400
    )
    st.plotly_chart(fig_std, use_container_width=True)
    
    if year_std.iloc[-1][sel_col] > year_std.iloc[0][sel_col]:
        st.info("📢 省际差异在扩大，资源配置不平等程度上升，需要加强均衡化投入")
    else:
        st.info("✅ 省际差异在缩小，资源配置均衡化取得成效")
'''
with open('macro_trend_monitoring.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("✅ 已完全重写 macro_trend_monitoring.py，函数名确定为 render_macro_trend_monitoring")
utils.set_state(success=True)
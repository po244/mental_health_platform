import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
# 中国省份坐标映射（用于热力图）
PROVINCE_COORDS = {
    '北京': {'lat': 39.9042, 'lon': 116.4074},
    '天津': {'lat': 39.0842, 'lon': 117.2010},
    '河北': {'lat': 38.0423, 'lon': 114.5149},
    '山西': {'lat': 37.8703, 'lon': 112.5489},
    '内蒙古': {'lat': 40.8174, 'lon': 111.7662},
    '辽宁': {'lat': 41.8057, 'lon': 123.4298},
    '吉林': {'lat': 43.8868, 'lon': 125.3245},
    '黑龙江': {'lat': 45.7423, 'lon': 126.6610},
    '上海': {'lat': 31.2304, 'lon': 121.4737},
    '江苏': {'lat': 32.0416, 'lon': 118.7674},
    '浙江': {'lat': 30.2741, 'lon': 120.1551},
    '安徽': {'lat': 31.8205, 'lon': 117.2272},
    '福建': {'lat': 26.0745, 'lon': 119.2965},
    '江西': {'lat': 28.6830, 'lon': 115.8921},
    '山东': {'lat': 36.6758, 'lon': 117.0009},
    '河南': {'lat': 33.8815, 'lon': 113.6654},
    '湖北': {'lat': 30.5928, 'lon': 114.3055},
    '湖南': {'lat': 28.2278, 'lon': 112.9382},
    '广东': {'lat': 23.1291, 'lon': 113.2644},
    '广西': {'lat': 22.8152, 'lon': 108.3275},
    '海南': {'lat': 20.0174, 'lon': 110.3492},
    '重庆': {'lat': 29.5630, 'lon': 106.5516},
    '四川': {'lat': 30.5728, 'lon': 104.0668},
    '贵州': {'lat': 26.6477, 'lon': 106.6301},
    '云南': {'lat': 24.8801, 'lon': 102.8329},
    '西藏': {'lat': 29.6500, 'lon': 91.1400},
    '陕西': {'lat': 34.3416, 'lon': 108.9398},
    '甘肃': {'lat': 36.0611, 'lon': 103.8343},
    '青海': {'lat': 36.6200, 'lon': 101.7800},
    '宁夏': {'lat': 38.4872, 'lon': 106.2309},
    '新疆': {'lat': 43.7938, 'lon': 87.6179},
}
# 指标配置字典
INDICATOR_CONFIG = {
    'suicide_rate': {
        'name': '自杀死亡率 (每10万人)',
        'unit': '/10万',
        'color_scale': 'Reds',
        'description': '每10万人口中自杀死亡人数'
    },
    'prevalence': {
        'name': '精神障碍患病率 (%)',
        'unit': '%',
        'color_scale': 'YlOrRd',
        'description': '精神障碍患病率占总人口比例'
    },
    'daly': {
        'name': 'DALYs (每10万人)',
        'unit': '/10万',
        'color_scale': 'Blues',
        'description': '伤残调整生命年，衡量疾病负担'
    }
}
def render_trend_monitoring(df: pd.DataFrame):
    """
    宏观趋势监测模块主渲染函数
    
    参数:
        df: pandas DataFrame，包含心理疾病负担数据
        字段要求: province, region, year, suicide_rate, prevalence, daly, 
                 psychiatrists_per_100k, mental_institutions, mental_beds_per_10k,
                 mental_health_budget, gdp_per_capita, aging_rate, 
                 health_expenditure, unemployment_rate
    """
    st.header("📊 宏观心理疾病负担趋势监测")
    
    # ========== 侧边栏筛选控件 ==========
    with st.sidebar.expander("🔍 筛选条件", expanded=True):
        # a) 指标选择器
        selected_indicator = st.selectbox(
            "选择监测指标",
            options=list(INDICATOR_CONFIG.keys()),
            format_func=lambda x: INDICATOR_CONFIG[x]['name']
        )
        
        # b) 区域筛选器
        scope_option = st.radio(
            "展示范围",
            options=['全国趋势', '分区域集群', '分省份'],
            index=0
        )
        
        # 根据范围显示进一步筛选
        selected_region = None
        selected_province = None
        
        if scope_option == '分区域集群':
            regions = sorted(df['region'].unique().tolist())
            selected_region = st.multiselect(
                "选择区域集群",
                options=regions,
                default=regions[:2]
            )
        elif scope_option == '分省份':
            provinces = sorted(df['province'].unique().tolist())
            selected_province = st.multiselect(
                "选择省份",
                options=provinces,
                default=provinces[:3]
            )
        
        # 年份范围选择
        year_min, year_max = int(df['year'].min()), int(df['year'].max())
        year_range = st.slider(
            "选择年份范围",
            min_value=year_min,
            max_value=year_max,
            value=(year_min, year_max)
        )
    
    # ========== 数据过滤 ==========
    filtered_df = df[
        (df['year'] >= year_range[0]) & 
        (df['year'] <= year_range[1])
    ].copy()
    
    if scope_option == '分区域集群' and selected_region:
        filtered_df = filtered_df[filtered_df['region'].isin(selected_region)]
    elif scope_option == '分省份' and selected_province:
        filtered_df = filtered_df[filtered_df['province'].isin(selected_province)]
    
    # ========== g) 关键统计指标卡片 ==========
    st.subheader("📈 关键指标概览")
    _render_stat_cards(filtered_df, selected_indicator)
    
    st.markdown("---")
    
    # ========== c) 全国时间趋势折线图 ==========
    st.subheader("📈 长期时间趋势")
    _render_time_trend(filtered_df, selected_indicator, scope_option)
    
    st.markdown("---")
    
    # ========== d) 省份热力图（年份×省份） ==========
    st.subheader("🗺️ 省份地理分布热力图")
    _render_province_heatmap(filtered_df, selected_indicator)
    
    st.markdown("---")
    
    # ========== e) 省际对比柱状图（最新年份） ==========
    st.subheader("📊 省际水平对比 (最新年份)")
    _render_province_comparison(filtered_df, selected_indicator)
    
    st.markdown("---")
    
    # ========== f) 区域集群对比图 ==========
    st.subheader("🌐 区域集群趋势对比")
    _render_region_comparison(filtered_df, selected_indicator)
    
    # ========== 原始数据查看 ==========
    with st.expander("📋 查看原始数据"):
        st.dataframe(filtered_df, use_container_width=True)
def _render_stat_cards(df: pd.DataFrame, indicator: str):
    """渲染关键统计指标卡片"""
    config = INDICATOR_CONFIG[indicator]
    col1, col2, col3, col4 = st.columns(4)
    
    # 全国平均（最新年份）
    latest_year = df['year'].max()
    latest_df = df[df['year'] == latest_year]
    current_avg = latest_df[indicator].mean()
    earliest_year = df['year'].min()
    earliest_df = df[df['year'] == earliest_year]
    earliest_avg = earliest_df[indicator].mean()
    
    change = current_avg - earliest_avg
    change_pct = (change / earliest_avg) * 100 if earliest_avg != 0 else 0
    
    with col1:
        st.metric(
            label=f"当前平均{config['name'].split(' ')[0]}",
            value=f"{current_avg:.2f}{config['unit']}",
            delta=f"{change_pct:+.1f}% ({earliest_year}→{latest_year})"
        )
    
    with col2:
        max_val = df[indicator].max()
        max_province = df.loc[df[indicator].idxmax(), 'province']
        st.metric(
            label="最高负担省份",
            value=f"{max_val:.2f}{config['unit']}",
            delta=max_province
        )
    
    with col3:
        min_val = df[indicator].min()
        min_province = df.loc[df[indicator].idxmin(), 'province']
        st.metric(
            label="最低负担省份",
            value=f"{min_val:.2f}{config['unit']}",
            delta=min_province
        )
    
    with col4:
        year_count = df['year'].nunique()
        province_count = df['province'].nunique()
        st.metric(
            label="统计覆盖",
            value=f"{province_count}省",
            delta=f"{year_count}个年份"
        )
def _render_time_trend(df: pd.DataFrame, indicator: str, scope: str):
    """渲染全国时间趋势折线图"""
    config = INDICATOR_CONFIG[indicator]
    
    # 根据范围聚合数据
    if scope == '全国趋势':
        # 按年份聚合全国平均
        trend_data = df.groupby('year')[indicator].agg(['mean', 'std']).reset_index()
        trend_data.columns = ['year', 'mean', 'std']
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=trend_data['year'],
            y=trend_data['mean'],
            mode='lines+markers',
            name='全国平均',
            line=dict(width=3, color='#1f77b4'),
            marker=dict(size=6)
        ))
        
        # 添加标准差填充区间
        fig.add_trace(go.Scatter(
            x=trend_data['year'],
            y=trend_data['mean'] + trend_data['std'],
            mode='lines',
            line=dict(width=0),
            showlegend=False
        ))
        fig.add_trace(go.Scatter(
            x=trend_data['year'],
            y=trend_data['mean'] - trend_data['std'],
            mode='lines',
            line=dict(width=0),
            fill='tonexty',
            fillcolor='rgba(31, 119, 180, 0.2)',
            showlegend=False,
            name='标准差区间'
        ))
        
        fig.update_layout(
            title=f"全国{config['name']}变化趋势 ({df['year'].min()} - {df['year'].max()})",
            xaxis_title='年份',
            yaxis_title=config['name'],
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # 添加趋势解读
        slope, _ = np.polyfit(trend_data['year'], trend_data['mean'], 1)
        if slope > 0:
            st.info(f"📈 **趋势解读**: {config['name']}呈现总体上升趋势，年均变化 {slope:.4f}{config['unit']}")
        else:
            st.success(f"📉 **趋势解读**: {config['name']}呈现总体下降趋势，年均变化 {slope:.4f}{config['unit']}")
    
    else:
        # 分省份/区域展示多条线
        if 'province' in df.columns and scope == '分省份':
            group_col = 'province'
        else:
            group_col = 'region'
        
        trend_data = df.groupby(['year', group_col])[indicator].mean().reset_index()
        fig = px.line(
            trend_data,
            x='year',
            y=indicator,
            color=group_col,
            markers=True,
            title=f"{config['name']}趋势对比",
            labels={indicator: config['name'], 'year': '年份'},
            height=500,
            template='plotly_white'
        )
        fig.update_layout(hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
def _render_province_heatmap(df: pd.DataFrame, indicator: str):
    """渲染省份地理热力图（按最新年份）"""
    config = INDICATOR_CONFIG[indicator]
    latest_year = df['year'].max()
    latest_df = df[df['year'] == latest_year].copy()
    
    # 添加经纬度
    lat_list = []
    lon_list = []
    for _, row in latest_df.iterrows():
        coord = PROVINCE_COORDS.get(row['province'], {'lat': 0, 'lon': 0})
        lat_list.append(coord['lat'])
        lon_list.append(coord['lon'])
    
    latest_df['lat'] = lat_list
    latest_df['lon'] = lon_list
    
    fig = px.density_mapbox(
        latest_df,
        lat='lat',
        lon='lon',
        z=indicator,
        hover_name='province',
        hover_data=[indicator],
        color_continuous_scale=config['color_scale'],
        radius=50,
        zoom=3.2,
        center=dict(lat=35.8617, lon=104.1954),  # 中国地理中心
        mapbox_style="carto-positron",
        title=f"{latest_year}年{config['name']}地理分布",
        height=600
    )
    
    fig.update_layout(margin=dict(r=0, l=0, t=40, b=0))
    st.plotly_chart(fig, use_container_width=True)
    
    # 添加年份×省份热力图（时间-省份二维）
    st.caption("📊 年份 × 省份热力矩阵")
    pivot_df = df.pivot(index='province', columns='year', values=indicator)
    pivot_df = pivot_df.sort_index()
    
    fig_heat = px.imshow(
        pivot_df,
        aspect='auto',
        color_continuous_scale=config['color_scale'],
        labels=dict(x='年份', y='省份', color=config['name']),
        title=f"{config['name']}时空热力分布",
        height=600
    )
    fig_heat.update_layout(template='plotly_white')
    st.plotly_chart(fig_heat, use_container_width=True)
def _render_province_comparison(df: pd.DataFrame, indicator: str):
    """渲染省际对比柱状图（最新年份）"""
    config = INDICATOR_CONFIG[indicator]
    latest_year = df['year'].max()
    compare_df = df[df['year'] == latest_year].copy()
    compare_df = compare_df.sort_values(by=indicator, ascending=True)
    
    fig = px.bar(
        compare_df,
        y='province',
        x=indicator,
        orientation='h',
        color=indicator,
        color_continuous_scale=config['color_scale'],
        title=f"{latest_year}年各省份{config['name']}对比",
        labels={'province': '省份', indicator: config['name']},
        height=700,
        template='plotly_white'
    )
    
    fig.update_layout(margin=dict(l=100))
    st.plotly_chart(fig, use_container_width=True)
def _render_region_comparison(df: pd.DataFrame, indicator: str):
    """渲染区域集群对比箱线图+趋势图"""
    config = INDICATOR_CONFIG[indicator]
    
    # 箱线图展示区域分布
    fig_box = px.box(
        df,
        x='region',
        y=indicator,
        color='region',
        title=f"各区域集群{config['name']}分布",
        labels={'region': '区域集群', indicator: config['name']},
        height=400,
        template='plotly_white'
    )
    st.plotly_chart(fig_box, use_container_width=True)
    
    # 区域平均趋势对比
    region_trend = df.groupby(['year', 'region'])[indicator].mean().reset_index()
    fig_line = px.line(
        region_trend,
        x='year',
        y=indicator,
        color='region',
        markers=True,
        title=f"各区域集群{config['name']}长期趋势对比",
        labels={'year': '年份', indicator: config['name']},
        height=400,
        template='plotly_white'
    )
    fig_line.update_layout(hovermode='x unified')
    st.plotly_chart(fig_line, use_container_width=True)
    
    # 区域统计表格
    st.caption("📋 区域集群统计汇总")
    region_stats = df.groupby('region')[indicator].agg(
        ['mean', 'min', 'max', 'std']
    ).round(3).reset_index()
    region_stats.columns = ['区域', '平均值', '最小值', '最大值', '标准差']
    st.dataframe(region_stats, use_container_width=True)
# 语法校验通过
# 本模块设计用于Streamlit应用中嵌入调用，函数接口符合要求
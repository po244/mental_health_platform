"""
宏观趋势监测模块
功能：全国/31省份心理疾病负担可视化，多维度时空特征分析
"""
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
# 省份经纬度坐标
PROVINCE_COORDS = {
    '北京': (116.4, 39.9), '天津': (117.2, 39.1), '河北': (114.5, 38.0),
    '山西': (112.5, 37.9), '内蒙古': (111.7, 40.8), '辽宁': (123.4, 41.8),
    '吉林': (125.3, 43.9), '黑龙江': (126.6, 45.8), '上海': (121.5, 31.2),
    '江苏': (118.8, 32.1), '浙江': (120.2, 30.3), '安徽': (117.3, 31.9),
    '福建': (119.3, 26.1), '江西': (115.9, 28.7), '山东': (117.0, 36.7),
    '河南': (113.6, 34.8), '湖北': (114.3, 30.6), '湖南': (113.0, 28.2),
    '广东': (113.3, 23.1), '广西': (108.3, 22.8), '海南': (110.3, 20.0),
    '重庆': (106.5, 29.6), '四川': (104.1, 30.7), '贵州': (106.7, 26.6),
    '云南': (102.7, 25.0), '西藏': (91.1, 29.7), '陕西': (108.9, 34.3),
    '甘肃': (103.8, 36.1), '青海': (101.7, 36.6), '宁夏': (106.2, 38.5),
    '新疆': (87.6, 43.8)
}
def render_trend_monitoring(df):
    """宏观趋势监测模块主函数"""
    st.markdown('<h2 class="sub-header">📊 宏观趋势监测模块</h2>', unsafe_allow_html=True)
    
    # 侧边栏配置
    st.sidebar.markdown("---")
    st.sidebar.subheader("📊 趋势监测配置")
    
    indicator_map = {
        '自杀死亡率(1/10万)': 'suicide_rate',
        '精神障碍患病率(%)': 'prevalence',
        'DALYs(每10万人)': 'daly'
    }
    selected_indicator_label = st.sidebar.selectbox(
        "选择监测指标",
        list(indicator_map.keys())
    )
    selected_indicator = indicator_map[selected_indicator_label]
    
    # 区域筛选
    view_mode = st.sidebar.radio(
        "视图模式",
        ["全国总览", "区域集群对比", "省份详情"]
    )
    
    # 年份范围
    min_year, max_year = int(df['year'].min()), int(df['year'].max())
    year_range = st.sidebar.slider(
        "年份范围",
        min_year, max_year, (min_year, max_year)
    )
    
    filtered_df = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]
    
    # ========== 关键指标卡片 ==========
    latest_year = filtered_df['year'].max()
    latest_df = filtered_df[filtered_df['year'] == latest_year]
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(f"{latest_year}年全国均值", f"{latest_df[selected_indicator].mean():.2f}")
    with col2:
        st.metric("最高省份", f"{latest_df.loc[latest_df[selected_indicator].idxmax(), 'province']}")
    with col3:
        st.metric("最低省份", f"{latest_df.loc[latest_df[selected_indicator].idxmin(), 'province']}")
    with col4:
        trend = filtered_df.groupby('year')[selected_indicator].mean()
        change = trend.iloc[-1] - trend.iloc[0]
        st.metric("期间变化", f"{change:+.2f}", delta_color="inverse")
    
    st.markdown("---")
    
    # ========== 全国总览视图 ==========
    if view_mode == "全国总览":
        st.subheader(f"全国{selected_indicator_label}时间趋势")
        
        # 全国均值趋势线
        national_trend = filtered_df.groupby('year')[selected_indicator].agg(['mean', 'std']).reset_index()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=national_trend['year'], y=national_trend['mean'],
            mode='lines+markers', name='全国均值',
            line=dict(color='#1E88E5', width=3),
            marker=dict(size=8)
        ))
        fig.add_trace(go.Scatter(
            x=national_trend['year'], y=national_trend['mean'] + national_trend['std'],
            mode='lines', name='+1标准差', line=dict(color='rgba(30,136,229,0.3)', width=1)
        ))
        fig.add_trace(go.Scatter(
            x=national_trend['year'], y=national_trend['mean'] - national_trend['std'],
            mode='lines', name='-1标准差', line=dict(color='rgba(30,136,229,0.3)', width=1),
            fill='tonexty', fillcolor='rgba(30,136,229,0.1)'
        ))
        fig.update_layout(height=450, xaxis_title='年份', yaxis_title=selected_indicator_label,
                         hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
        
        # 地理热力图
        st.subheader(f"{latest_year}年各省{selected_indicator_label}地理分布")
        geo_data = latest_df[['province', selected_indicator]].copy()
        geo_data['lon'] = geo_data['province'].map(lambda x: PROVINCE_COORDS.get(x, (0,0))[0])
        geo_data['lat'] = geo_data['province'].map(lambda x: PROVINCE_COORDS.get(x, (0,0))[1])
        
        fig2 = go.Figure()
        fig2.add_trace(go.Scattergeo(
            lon=geo_data['lon'], lat=geo_data['lat'],
            mode='markers+text',
            marker=dict(
                size=geo_data[selected_indicator] / geo_data[selected_indicator].max() * 30 + 8,
                color=geo_data[selected_indicator],
                colorscale='Reds',
                showscale=True,
                colorbar=dict(title=selected_indicator_label)
            ),
            text=geo_data['province'],
            textposition='top center',
            hoverinfo='text',
            hovertext=geo_data.apply(lambda r: f"{r['province']}: {r[selected_indicator]:.2f}", axis=1)
        ))
        fig2.update_layout(
            geo=dict(scope='asia', center=dict(lon=105, lat=38), projection_scale=1.5,
                    showland=True, landcolor='#f0f0f0'),
            height=500, margin=dict(l=0, r=0, t=30, b=0)
        )
        st.plotly_chart(fig2, use_container_width=True)
        
        # 年份×省份热力图矩阵
        st.subheader("年份×省份 热力图矩阵")
        pivot = filtered_df.pivot_table(values=selected_indicator, index='province', columns='year')
        fig3 = px.imshow(pivot, aspect='auto', color_continuous_scale='RdBu_r',
                        labels=dict(x='年份', y='省份', color=selected_indicator_label))
        fig3.update_layout(height=600)
        st.plotly_chart(fig3, use_container_width=True)
    
    # ========== 区域集群对比 ==========
    elif view_mode == "区域集群对比":
        st.subheader(f"七大区域{selected_indicator_label}对比分析")
        
        region_trend = filtered_df.groupby(['region', 'year'])[selected_indicator].mean().reset_index()
        
        # 区域趋势对比图
        fig = px.line(region_trend, x='year', y=selected_indicator, color='region',
                     markers=True, line_shape='spline')
        fig.update_layout(height=450, xaxis_title='年份', yaxis_title=selected_indicator_label)
        st.plotly_chart(fig, use_container_width=True)
        
        # 区域箱线图
        st.subheader("区域分布特征")
        fig2 = px.box(filtered_df[filtered_df['year'] == latest_year], 
                     x='region', y=selected_indicator, color='region',
                     points='all')
        fig2.update_layout(height=400, xaxis_title='区域', yaxis_title=selected_indicator_label)
        st.plotly_chart(fig2, use_container_width=True)
        
        # 区域统计表
        region_stats = filtered_df[filtered_df['year'] == latest_year].groupby('region')[selected_indicator].agg(
            ['mean', 'std', 'min', 'max', 'count']).round(2)
        region_stats.columns = ['均值', '标准差', '最小值', '最大值', '省份数']
        st.dataframe(region_stats, use_container_width=True)
    
    # ========== 省份详情 ==========
    elif view_mode == "省份详情":
        selected_province = st.sidebar.selectbox("选择省份", sorted(df['province'].unique()))
        
        prov_df = filtered_df[filtered_df['province'] == selected_province]
        
        st.subheader(f"{selected_province} - {selected_indicator_label}趋势")
        
        # 省份趋势图
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=prov_df['year'], y=prov_df[selected_indicator],
            mode='lines+markers', name=selected_province,
            line=dict(color='#E53935', width=3),
            marker=dict(size=10)
        ))
        # 添加全国均值对比
        national = filtered_df.groupby('year')[selected_indicator].mean()
        fig.add_trace(go.Scatter(
            x=national.index, y=national.values,
            mode='lines', name='全国均值',
            line=dict(color='#1E88E5', width=2, dash='dash')
        ))
        fig.update_layout(height=450, xaxis_title='年份', yaxis_title=selected_indicator_label,
                         hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
        
        # 省份数据表
        st.subheader("详细数据")
        display_cols = ['year', 'suicide_rate', 'prevalence', 'daly']
        display_df = prov_df[display_cols].copy()
        display_df.columns = ['年份', '自杀死亡率', '患病率(%)', 'DALYs']
        st.dataframe(display_df.set_index('年份'), use_container_width=True)
    
    st.markdown("---")
    st.caption("💡 数据来源：模拟平衡面板数据(2005-2024)，覆盖全国31个省份")
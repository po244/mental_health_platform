"""
宏观趋势监测模块
功能：全国整体趋势、地理热力图、单省份分析
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
def render_macro_trend_monitoring(df):
    st.subheader("📊 宏观趋势监测")
    st.markdown("监测全国及各省份心理健康疾病负担的时空变化趋势")
    
    tab1, tab2, tab3 = st.tabs(["📈 全国整体趋势", "🗺️ 地理分布热力图", "🏙️ 单省份分析"])
    
    with tab1:
        render_national_trend(df)
    with tab2:
        render_geo_heatmap(df)
    with tab3:
        render_province_trend(df)
def render_national_trend(df):
    """全国整体趋势"""
    st.markdown("### 全国年度平均指标变化趋势 (2005-2024)")
    indicators = {
        'suicide_rate': '自杀死亡率 (每10万人)',
        'prevalence': '精神障碍患病率 (%)',
        'daly': 'DALYs损失 (每10万人)',
        'psychiatrists_per_100k': '精神科医师数 (每10万人)'
    }
    selected = st.multiselect("选择指标展示", list(indicators.keys()),
                               default=['suicide_rate', 'prevalence'],
                               format_func=lambda x: indicators[x])
    if not selected:
        st.warning("请至少选择一个指标")
        return
    
    # 计算全国年度平均
    national_avg = df.groupby('year')[selected].mean().reset_index()
    # 长格式转换
    df_melt = national_avg.melt(id_vars=['year'], value_vars=selected,
                                 var_name='indicator', value_name='value')
    df_melt['indicator_name'] = df_melt['indicator'].map(indicators)
    
    fig = px.line(df_melt, x='year', y='value', color='indicator_name',
                  title='全国心理健康指标年度变化趋势',
                  labels={'value': '数值', 'year': '年份', 'indicator_name': '指标'},
                  template='plotly_white', markers=True)
    fig.update_layout(height=500, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5))
    st.plotly_chart(fig, use_container_width=True)
    
    # 区域分组展示
    st.markdown("---")
    st.markdown("### 七大区域对比")
    selected_ind = st.selectbox("选择指标查看区域趋势", list(indicators.keys()), format_func=lambda x: indicators[x])
    region_avg = df.groupby(['region', 'year'])[selected_ind].mean().reset_index()
    fig2 = px.line(region_avg, x='year', y=selected_ind, color='region',
                   title=f'各区域{indicators[selected_ind]}趋势对比',
                   labels={selected_ind: indicators[selected_ind], 'year': '年份', 'region': '区域'},
                   template='plotly_white', markers=True)
    fig2.update_layout(height=500)
    st.plotly_chart(fig2, use_container_width=True)
def render_geo_heatmap(df):
    """地理分布热力图"""
    st.markdown("### 最新年份全国地理分布热力图")
    latest_year = df['year'].max()
    year_selected = st.slider("选择年份查看", df['year'].min(), df['year'].max(), latest_year)
    indicators = {
        'suicide_rate': '自杀死亡率 (每10万人)',
        'prevalence': '精神障碍患病率 (%)',
        'daly': 'DALYs损失 (每10万人)'
    }
    selected_ind = st.selectbox("选择指标", list(indicators.keys()), format_func=lambda x: indicators[x])
    year_df = df[df['year'] == year_selected].copy()
    
    # 添加省份坐标
    province_coords = {
        '北京': (116.4, 39.9), '天津': (117.2, 39.1), '河北': (114.5, 38.0),
        '山西': (112.5, 37.9), '内蒙古': (111.7, 40.8), '辽宁': (123.4, 41.8),
        '吉林': (125.3, 43.9), '黑龙江': (126.6, 45.8), '上海': (121.5, 31.2),
        '江苏': (118.8, 32.1), '浙江': (120.2, 30.3), '安徽': (117.3, 31.9),
        '福建': (119.3, 26.1), '江西': (115.9, 28.7), '山东': (117.0, 36.6),
        '河南': (113.7, 34.8), '湖北': (114.3, 30.5), '湖南': (112.9, 28.2),
        '广东': (113.3, 23.1), '广西': (108.3, 22.8), '海南': (110.3, 20.0),
        '重庆': (106.5, 29.6), '四川': (104.0, 30.7), '贵州': (106.7, 26.6),
        '云南': (102.7, 25.0), '西藏': (91.1, 29.7), '陕西': (108.9, 34.3),
        '甘肃': (103.8, 36.0), '青海': (101.8, 36.6), '宁夏': (106.3, 38.5),
        '新疆': (87.6, 43.8)
    }
    
    year_df['lon'] = year_df['province'].map(lambda x: province_coords.get(x, (105, 35))[0])
    year_df['lat'] = year_df['province'].map(lambda x: province_coords.get(x, (105, 35))[1])
    
    # 创建热力图（使用散点图模拟）
    fig = px.scatter_geo(year_df,
                         lon='lon',
                         lat='lat',
                         color=selected_ind,
                         size=selected_ind,
                         size_max=40,
                         color_continuous_scale='Reds',
                         scope='asia',
                         hover_name='province',
                         hover_data=[selected_ind],
                         labels={selected_ind: indicators[selected_ind]},
                         title=f'{year_selected}年全国{indicators[selected_ind]}地理分布')
    
    # 设置地图布局
    fig.update_geos(
        scope='asia',
        center=dict(lon=105, lat=38),
        projection_scale=4.8,
        visible=True,
        resolution=110,
        showcountries=True,
        countrycolor="#666",
        countrywidth=1.5,
        showsubunits=True,
        subunitcolor="#1a1a1a",
        subunitwidth=3,
        coastlinewidth=1.5,
        landcolor="#ffffff",
        oceancolor="#ffffff",
        lataxis=dict(range=[18, 54]),
        lonaxis=dict(range=[73, 135]),
        showcoastlines=True,
        coastlinecolor="#666"
    )
    
    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)
def render_province_trend(df):
    """单省份趋势"""
    st.markdown("### 单个省份时间趋势分析")
    provinces = sorted(df['province'].unique().tolist())
    selected_prov = st.selectbox("选择省份", provinces)
    indicators = {
        'suicide_rate': '自杀死亡率 (每10万人)',
        'prevalence': '精神障碍患病率 (%)',
        'daly': 'DALYs损失 (每10万人)',
        'psychiatrists_per_100k': '精神科医师数 (每10万人)',
        'gdp_per_capita': '人均GDP (元)',
        'aging_rate': '老龄化率 (%)'
    }
    prov_df = df[df['province'] == selected_prov].copy()
    selected_inds = st.multiselect("选择指标展示", list(indicators.keys()),
                                   default=['suicide_rate', 'prevalence'],
                                   format_func=lambda x: indicators[x])
    if not selected_inds:
        st.warning("请选择至少一个指标")
        return
    
    df_melt = prov_df.melt(id_vars=['year'], value_vars=selected_inds,
                            var_name='ind', value_name='value')
    df_melt['ind_name'] = df_melt['ind'].map(indicators)
    
    fig = px.line(df_melt, x='year', y='value', color='ind_name',
                  title=f'{selected_prov}心理健康指标变化趋势 (2005-2024)',
                  template='plotly_white', markers=True)
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    with st.expander("查看原始数据"):
        st.dataframe(prov_df, use_container_width=True)
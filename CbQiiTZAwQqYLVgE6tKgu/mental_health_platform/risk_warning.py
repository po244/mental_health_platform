"""
区域风险预警模块
功能：
- ARIMA时间序列预测
- 基于预测值进行风险分级
- 高风险区域识别预警
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_absolute_percentage_error
indicator_names = {
    'suicide_rate': '自杀死亡率 (每10万人)',
    'prevalence': '精神障碍患病率 (%)',
    'daly': 'DALYs疾病负担 (每10万人)'
}
risk_colors = {
    '低风险': '#28a745',
    '中风险': '#ffc107',
    '高风险': '#fd7e14',
    '极高风险': '#dc3545'
}
def calculate_risk_level(value, thresholds):
    """根据阈值计算风险等级"""
    if value <= thresholds[0]:
        return 1, '低风险', risk_colors['低风险']
    elif value <= thresholds[1]:
        return 2, '中风险', risk_colors['中风险']
    elif value <= thresholds[2]:
        return 3, '高风险', risk_colors['高风险']
    else:
        return 4, '极高风险', risk_colors['极高风险']
def arima_forecast(series, forecast_years=5):
    """ARIMA时间序列预测"""
    series_clean = series.dropna()
    # 简单选择阶数 (p,d,q)
    model = ARIMA(series_clean, order=(1,1,0))
    results = model.fit()
    forecast = results.get_forecast(steps=forecast_years)
    mean_forecast = forecast.predicted_mean
    conf_int = forecast.conf_int()
    return mean_forecast, conf_int, results
def render_risk_warning(df):
    st.subheader("🔮 区域风险预警")
    st.markdown("基于ARIMA时间序列模型预测未来心理疾病负担趋势，自动识别高风险区域")
    # 参数选择
    col1, col2 = st.columns(2)
    with col1:
        selected_indicator = st.selectbox(
            "选择预测指标", list(indicator_names.keys()),
            format_func=lambda x: indicator_names[x])
    with col2:
        forecast_years = st.slider("预测年份长度", 3, 10, 5)
    st.markdown("---")
    # 对每个省份做预测
    provinces = sorted(df['province'].unique())
    all_results = []
    progress_bar = st.progress(0)
    for i, prov in enumerate(provinces):
        prov_data = df[df['province'] == prov][selected_indicator].values
        try:
            forecast, conf_int, model_res = arima_forecast(
                pd.Series(prov_data), forecast_years
            )
            latest_value = prov_data[-1]
            last_year = df['year'].max()
            future_years = list(range(last_year+1, last_year+1+forecast_years))
            for y, val in zip(future_years, forecast):
                all_results.append({
                    'province': prov,
                    'year': y,
                    'prediction': val,
                    'latest_value': latest_value
                })
        except Exception as e:
            # 如果ARIMA失败，用简单线性趋势预测
            years = df[df['province'] == prov]['year'].values
            x = np.arange(len(years))
            z = np.polyfit(x, prov_data, 1)
            p = np.poly1d(z)
            last_year = df['year'].max()
            for j in range(forecast_years):
                future_x = len(years) + j
                val = p(future_x)
                all_results.append({
                    'province': prov,
                    'year': last_year + 1 + j,
                    'prediction': val,
                    'latest_value': prov_data[-1]
                })
        progress_bar.progress((i+1)/len(provinces))
    forecast_df = pd.DataFrame(all_results)
    # 获取最终预测年份（最远）
    final_year = forecast_df['year'].max()
    final_forecast = forecast_df[forecast_df['year'] == final_year].copy()
    # 计算分位数阈值
    thresholds = [
        final_forecast['prediction'].quantile(0.25),
        final_forecast['prediction'].quantile(0.50),
        final_forecast['prediction'].quantile(0.75)
    ]
    # 添加风险标签
    final_forecast['risk_level'] = final_forecast['prediction'].apply(
        lambda x: calculate_risk_level(x, thresholds)[0]
    )
    final_forecast['risk_label'] = final_forecast['prediction'].apply(
        lambda x: calculate_risk_level(x, thresholds)[1]
    )
    final_forecast['color'] = final_forecast['prediction'].apply(
        lambda x: calculate_risk_level(x, thresholds)[2]
    )
    # 地理风险分布图
    st.markdown(f"### 🗺️ {final_year}年预测风险等级地理分布")
    fig = px.scatter_geo(final_forecast,
                         locations='province',
                         locationmode='country names',
                         color='risk_label',
                         color_discrete_map=risk_colors,
                         size='prediction',
                         size_max=20,
                         scope='asia',
                         hover_name='province',
                         hover_data=['prediction', 'risk_label'],
                         title=f'{final_year}年{indicator_names[selected_indicator]}预测风险分布',
                         category_orders={'risk_label': ['低风险', '中风险', '高风险', '极高风险']})
    fig.update_geos(fitbounds="locations", visible=True)
    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)
    # 高风险清单
    st.markdown("---")
    st.subheader("🎯 高风险省份清单")
    high_risk_provinces = final_forecast[final_forecast['risk_level'] >= 3].sort_values('prediction', ascending=False)
    if len(high_risk_provinces) > 0:
        st.success(f"✅ 共识别出 **{len(high_risk_provinces)}** 个高风险省份（红色标注）")
        display_df = high_risk_provinces[['province', 'prediction', 'risk_label']].copy()
        display_df.columns = ['省份', f'{selected_indicator}预测值', '风险等级']
        # 添加风险图标
        display_df['风险等级'] = display_df['风险等级'].apply(
            lambda x: f"🔴 {x}" if x in ['高风险', '极高风险'] else f"🟡 {x}"
        )
        st.dataframe(display_df.style.map(
            lambda x: 'background-color: #ffcccc' if '🔴' in x else 'background-color: #fff3cd',
            subset=['风险等级']
        ), use_container_width=True)
    else:
        st.info("ℹ️ 当前所有省份风险等级均在可控范围内")
    st.markdown("---")
    st.subheader("🎛️ 风险等级仪表盘")
    # 选择省份查看详细预测
    selected_prov = st.selectbox("选择省份查看详细预测趋势", provinces)
    prov_series = df[df['province'] == selected_prov][['year', selected_indicator]]
    prov_hist = prov_series[selected_indicator].values
    last_year = df['year'].max()
    forecast_values, conf_int, model = arima_forecast(pd.Series(prov_hist), forecast_years)
    future_years = list(range(last_year+1, last_year+1+forecast_years))
    fig = go.Figure()
    # 历史数据
    fig.add_trace(go.Scatter(
        x=prov_series['year'], y=prov_series[selected_indicator],
        mode='lines+markers', name='历史数据', line=dict(color='#1f77b4')
    ))
    # 预测
    fig.add_trace(go.Scatter(
        x=future_years, y=forecast_values,
        mode='lines+markers', name='预测趋势', line=dict(color='#ff7f0e', dash='dash')
    ))
    # 置信区间
    lower = conf_int.iloc[:, 0].values.tolist()
    upper = conf_int.iloc[:, 1].values.tolist()
    fig.add_trace(go.Scatter(
        x=future_years + future_years[::-1],
        y=upper + lower[::-1],
        fill='toself',
        fillcolor='rgba(255,127,14,0.2)',
        line=dict(color='rgba(255,127,14,0)),
        showlegend=False,
        name='95%置信区间'
    ))
    # 计算风险等级
    latest_forecast_value = forecast_values.iloc[-1] if hasattr(forecast_values, 'iloc') else forecast_values[-1]
    risk_level, risk_label, risk_color = calculate_risk_level(latest_forecast_value, thresholds)
    fig.update_layout(
        title=f'{selected_prov} {indicator_names[selected_indicator]}历史趋势与{forecast_years}年预测',
        xaxis_title='年份',
        yaxis_title=indicator_names[selected_indicator],
        template='plotly_white',
        height=500,
        annotations=[
            dict(x=0.02, y=0.95,
                 text=f'预测终点风险等级: <b style="color:{risk_color}">{risk_label}</b>',
                 xref='paper', yref='paper',
                 showarrow=False,
                 font=dict(size=14))
        ]
    )
    st.info(f"**当前风险等级**: {risk_label} (等级 {risk_level})")
    st.plotly_chart(fig, use_container_width=True)
    # 模型诊断
    with st.expander("模型诊断信息"):
        if 'model' in locals():
            st.write(f"ARIMA模型拟合结果摘要:")
            st.code(str(model.summary()))
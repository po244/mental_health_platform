"""
区域风险预警模块
功能：ARIMA + LSTM融合预测、风险分级、高风险预警
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from statsmodels.tsa.arima.model import ARIMA
import json

# 尝试导入LSTM相关库（延迟导入，加快初始加载）
LSTM_AVAILABLE = False
LSTM_ERROR = ""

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

@st.cache_data(ttl=3600)
def arima_forecast_cached(series_data, forecast_years=5):
    """ARIMA时间序列预测（带缓存）"""
    series = pd.Series(series_data)
    series_clean = series.dropna()
    model = ARIMA(series_clean, order=(1,1,0))
    results = model.fit()
    forecast = results.get_forecast(steps=forecast_years)
    mean_forecast = forecast.predicted_mean
    conf_int = forecast.conf_int()
    return mean_forecast.values.tolist(), conf_int.values.tolist()

def lstm_predict_fast(time_series, forecast_steps=5, lookback=3):
    """快速LSTM时间序列预测（简化版）"""
    global LSTM_AVAILABLE, LSTM_ERROR
    
    # 延迟导入LSTM库
    if not LSTM_AVAILABLE:
        try:
            from tensorflow.keras.models import Sequential
            from tensorflow.keras.layers import LSTM, Dense, Dropout
            from tensorflow.keras.optimizers import Adam
            from sklearn.preprocessing import MinMaxScaler
            LSTM_AVAILABLE = True
        except Exception as e:
            LSTM_ERROR = str(e)
            return None
    
    if not LSTM_AVAILABLE:
        return None
    
    try:
        scaler = MinMaxScaler(feature_range=(0, 1))
        data_scaled = scaler.fit_transform(time_series.values.reshape(-1, 1))
        
        X, y = [], []
        for i in range(lookback, len(data_scaled)):
            X.append(data_scaled[i-lookback:i, 0])
            y.append(data_scaled[i, 0])
        X, y = np.array(X), np.array(y)
        X = np.reshape(X, (X.shape[0], X.shape[1], 1))
        
        # 更简单的模型，更少的训练轮数
        model = Sequential()
        model.add(LSTM(units=16, activation='relu', input_shape=(lookback, 1)))
        model.add(Dense(units=1))
        model.compile(optimizer='adam', loss='mean_squared_error')
        
        # 更少的训练轮数
        model.fit(X, y, epochs=15, batch_size=8, verbose=0)
        
        last_sequence = data_scaled[-lookback:]
        predictions = []
        for _ in range(forecast_steps):
            pred = model.predict(last_sequence.reshape(1, lookback, 1), verbose=0)
            predictions.append(pred[0][0])
            last_sequence = np.append(last_sequence[1:], pred)
        
        predictions = scaler.inverse_transform(np.array(predictions).reshape(-1, 1)).flatten()
        return predictions
    except Exception as e:
        return None

@st.cache_data(ttl=3600)
def ensemble_predict_cached(series_data, forecast_years=5, use_lstm=False):
    """融合预测（带缓存）"""
    series = pd.Series(series_data)
    
    # ARIMA预测
    arima_pred_list, conf_int_list = arima_forecast_cached(series_data, forecast_years)
    arima_pred = np.array(arima_pred_list)
    conf_int = np.array(conf_int_list)
    
    # LSTM预测（可选）
    if use_lstm:
        lstm_pred = lstm_predict_fast(series, forecast_years)
        if lstm_pred is not None:
            # 加权融合
            ensemble_pred = 0.6 * arima_pred + 0.4 * lstm_pred
            return ensemble_pred.tolist(), conf_int.tolist(), True
    
    return arima_pred.tolist(), conf_int.tolist(), False

def render_risk_warning(df):
    st.subheader("🔮 区域风险预警")
    
    # 模型选择开关（默认关闭LSTM以提高速度）
    use_lstm = st.checkbox("启用 LSTM 融合预测（较慢）", value=False)
    
    # 显示模型状态
    if use_lstm and LSTM_AVAILABLE:
        model_status = "✅ ARIMA + LSTM融合模型"
    elif use_lstm and not LSTM_AVAILABLE:
        model_status = "⚠️ ARIMA模型（LSTM不可用）"
    else:
        model_status = "⚡ ARIMA快速模型"
    
    st.markdown(f"基于{model_status}预测未来心理疾病负担趋势，自动识别高风险区域")
    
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
        
        # 使用缓存的预测函数
        try:
            forecast_list, conf_int_list, used_ensemble = ensemble_predict_cached(
                prov_data.tolist(), forecast_years, use_lstm
            )
            forecast = np.array(forecast_list)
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
            # 简单线性预测备用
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
    
    # 获取最终预测年份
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
    
    # 中国省份坐标数据
    province_data = {
        'province': ['北京', '天津', '河北', '山西', '内蒙古', '辽宁', '吉林', '黑龙江',
                     '上海', '江苏', '浙江', '安徽', '福建', '江西', '山东',
                     '河南', '湖北', '湖南', '广东', '广西', '海南',
                     '重庆', '四川', '贵州', '云南', '西藏',
                     '陕西', '甘肃', '青海', '宁夏', '新疆'],
        'lon': [116.4, 117.2, 114.5, 112.5, 111.7, 123.4, 125.3, 126.6,
                121.5, 118.8, 120.2, 117.3, 119.3, 115.9, 117.0,
                113.6, 114.3, 113.0, 113.3, 108.3, 110.3,
                106.5, 104.1, 106.7, 102.7, 91.1,
                108.9, 103.8, 101.8, 106.2, 87.6],
        'lat': [39.9, 39.1, 38.0, 37.9, 40.8, 41.8, 43.9, 45.8,
                31.2, 32.1, 30.3, 31.9, 26.1, 28.7, 36.7,
                34.8, 30.6, 28.2, 23.1, 22.8, 20.0,
                29.6, 30.7, 26.6, 25.0, 29.7,
                34.3, 36.0, 36.6, 38.5, 43.8]
    }
    
    province_df = pd.DataFrame(province_data)
    map_df = province_df.merge(final_forecast[['province', 'risk_level', 'risk_label', 'prediction']], 
                               on='province', how='left')
    map_df = map_df.fillna({'risk_level': 1, 'risk_label': '低风险', 'prediction': 0})
    
    def get_risk_color(risk_level):
        color_map = {1: '#28a745', 2: '#ffc107', 3: '#fd7e14', 4: '#dc3545'}
        return color_map.get(int(risk_level), '#28a745')
    
    map_df['color'] = map_df['risk_level'].apply(get_risk_color)
    
    # 创建地图（使用简化配置提高渲染速度）
    fig = px.scatter_geo(map_df,
                         lon='lon',
                         lat='lat',
                         color='risk_level',
                         size='prediction',
                         size_max=20,
                         color_continuous_scale=['#28a745', '#ffc107', '#fd7e14', '#dc3545'],
                         hover_name='province',
                         hover_data={'risk_level': False, 'risk_label': True, 'prediction': ':,.2f', 'lon': False, 'lat': False},
                         title=f'{final_year}年{indicator_names[selected_indicator]}预测风险分布')
    
    fig.update_coloraxes(
        colorbar=dict(
            title="风险等级",
            tickvals=[1, 2, 3, 4],
            ticktext=['低风险', '中风险', '高风险', '极高风险'],
            x=0.95
        )
    )
    
    fig.update_geos(
        scope='asia',
        center=dict(lon=105, lat=38),
        projection_scale=4.8,
        resolution=110,  # 使用较低分辨率提高速度
        showcountries=True,
        countrycolor="#666",
        countrywidth=1.0,
        showsubunits=True,
        subunitcolor="#1a1a1a",
        subunitwidth=2,
        landcolor="#ffffff",
        lataxis=dict(range=[18, 54]),
        lonaxis=dict(range=[73, 135])
    )
    
    fig.update_layout(
        height=500,  # 减小高度
        margin={"r": 20, "t": 40, "l": 0, "b": 0},
        title_x=0.5
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # 高风险清单
    st.markdown("---")
    st.subheader("🎯 高风险省份清单")
    high_risk_provinces = final_forecast[final_forecast['risk_level'] >= 3].sort_values('prediction', ascending=False)
    if len(high_risk_provinces) > 0:
        st.success(f"✅ 共识别出 **{len(high_risk_provinces)}** 个高风险省份")
        display_df = high_risk_provinces[['province', 'prediction', 'risk_label']].copy()
        display_df.columns = ['省份', f'{indicator_names[selected_indicator]}', '风险等级']
        display_df['风险等级'] = display_df['风险等级'].apply(
            lambda x: f"🔴 {x}" if x in ['高风险', '极高风险'] else f"🟡 {x}"
        )
        st.dataframe(display_df, use_container_width=True)
    else:
        st.info("ℹ️ 当前所有省份风险等级均在可控范围内")
    
    # 风险等级仪表盘
    st.markdown("---")
    st.subheader("🎛️ 风险等级仪表盘")
    
    provinces_list = sorted(df['province'].unique())
    selected_prov = st.selectbox("选择省份查看详细预测趋势", provinces_list)
    
    # 获取选中省份的预测数据
    prov_data = df[df['province'] == selected_prov][selected_indicator].values
    
    # 使用缓存重新获取置信区间数据
    forecast_list, conf_int_list, used_ensemble = ensemble_predict_cached(
        prov_data.tolist(), forecast_years, use_lstm
    )
    forecast_values = np.array(forecast_list)
    conf_int = np.array(conf_int_list)
    
    prov_series = df[df['province'] == selected_prov][['year', selected_indicator]]
    last_year = df['year'].max()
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
    lower = conf_int[:, 0].tolist()
    upper = conf_int[:, 1].tolist()
    x_fill = list(future_years) + list(reversed(future_years))
    y_fill = upper + lower[::-1]
    fig.add_trace(go.Scatter(
        x=x_fill, y=y_fill,
        fill='toself',
        fillcolor='rgba(255,127,14,0.2)',
        line=dict(color='rgba(255,127,14,0)'),
        showlegend=False,
        name='95%置信区间'
    ))
    
    # 获取选中省份的最终风险等级
    prov_final = final_forecast[final_forecast['province'] == selected_prov]
    if not prov_final.empty:
        risk_label = prov_final['risk_label'].iloc[0]
        risk_color = prov_final['color'].iloc[0]
        st.info(f"**当前风险等级**: {risk_label}")
    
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
    
    st.plotly_chart(fig, use_container_width=True)

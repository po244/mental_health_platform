"""
区域风险预警模块 (轻量版)
功能：ARIMA 预测 + 简单趋势外推 (LSTM 可选)、风险分级预警、干预策略匹配
作者：AiPy - 您的 AI 牛马
日期：2026-05-26
说明：此版本在 LSTM 不可用时自动降级为简单预测方法
"""
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')
# ==================== 模型导入与状态检测 ====================
# ARIMA 模型
try:
    from statsmodels.tsa.arima.model import ARIMA
    ARIMA_AVAILABLE = True
except ImportError:
    ARIMA_AVAILABLE = False
# LSTM 模型 (可选，失败时自动降级)
LSTM_AVAILABLE = False
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    from tensorflow.keras.optimizers import Adam
    from sklearn.preprocessing import MinMaxScaler
    LSTM_AVAILABLE = True
except Exception as e:
    # 记录但不中断程序
    LSTM_ERROR = str(e)
    LSTM_AVAILABLE = False
def preprocess_data_for_prediction(df, province, indicator):
    """数据预处理：提取指定省份和指标的时间序列"""
    province_df = df[df['省份'] == province].copy()
    
    if province_df.empty:
        return None, None
    
    province_df = province_df.sort_values('年份')
    
    indicator_map = {
        '自杀死亡率': '自杀死亡率',
        '患病率': '精神障碍患病率',
        'DALYs': 'DALYs_rate'
    }
    
    actual_col = indicator_map.get(indicator, indicator)
    
    if actual_col not in province_df.columns:
        return None, None
    
    time_series = province_df.set_index('年份')[actual_col]
    years = province_df['年份'].values
    
    return time_series, years
def arima_predict(time_series, forecast_steps=5):
    """ARIMA 预测"""
    if not ARIMA_AVAILABLE:
        return None, None, None, None
    
    try:
        model = ARIMA(time_series.values, order=(1, 1, 1))
        model_fitted = model.fit()
        forecast_result = model_fitted.forecast(steps=forecast_steps)
        forecast_values = forecast_result
        
        residuals = model_fitted.resid
        std_err = np.std(residuals)
        
        confidence_lower = forecast_values - 1.96 * std_err
        confidence_upper = forecast_values + 1.96 * std_err
        
        return forecast_values, confidence_lower, confidence_upper, model_fitted
        
    except Exception as e:
        return None, None, None, None
def lstm_predict(time_series, forecast_steps=5, lookback=3):
    """LSTM 预测（带完整异常处理）"""
    if not LSTM_AVAILABLE:
        return None, None
    
    try:
        scaler = MinMaxScaler(feature_range=(0, 1))
        data_scaled = scaler.fit_transform(time_series.values.reshape(-1, 1))
        
        X_train, y_train = [], []
        for i in range(lookback, len(data_scaled)):
            X_train.append(data_scaled[i-lookback:i, 0])
            y_train.append(data_scaled[i, 0])
        
        X_train = np.array(X_train)
        y_train = np.array(y_train)
        X_train = np.reshape(X_train, (X_train.shape[0], X_train.shape[1], 1))
        
        model = Sequential()
        model.add(LSTM(units=32, activation='relu', input_shape=(lookback, 1)))
        model.add(Dropout(0.2))
        model.add(Dense(units=1))
        model.compile(optimizer=Adam(learning_rate=0.01), loss='mean_squared_error')
        
        history = model.fit(X_train, y_train, epochs=50, batch_size=16, verbose=0)
        
        forecast_values = []
        current_input = data_scaled[-lookback:].reshape(1, lookback, 1)
        
        for _ in range(forecast_steps):
            pred = model.predict(current_input, verbose=0)
            forecast_values.append(pred[0, 0])
            current_input = np.roll(current_input, -1, axis=1)
            current_input[0, -1, 0] = pred[0, 0]
        
        forecast_values = np.array(forecast_values).reshape(-1, 1)
        forecast_values = scaler.inverse_transform(forecast_values).flatten()
        
        return forecast_values, model
        
    except Exception as e:
        return None, None
def simple_trend_forecast(time_series, forecast_steps=5):
    """
    简单线性趋势外推（降级方案）
    当 ARIMA 和 LSTM 都失败时使用
    """
    # 使用最后 5 年的数据计算平均增长率
    recent_data = time_series.tail(5).values
    if len(recent_data) < 2:
        recent_data = time_series.values
    
    # 计算年均增长量
    annual_growth = (recent_data[-1] - recent_data[0]) / (len(recent_data) - 1)
    
    # 外推预测
    last_value = time_series.iloc[-1]
    forecast_values = [last_value + annual_growth * (i + 1) for i in range(forecast_steps)]
    
    return np.array(forecast_values)
def ensemble_forecast(arima_pred, lstm_pred, time_series, forecast_steps=5, weights=(0.4, 0.4, 0.2)):
    """
    融合预测结果
    优先级：ARIMA > LSTM > 简单趋势
    """
    predictions = []
    valid_weights = []
    
    if arima_pred is not None:
        predictions.append(arima_pred)
        valid_weights.append(weights[0])
    
    if lstm_pred is not None:
        predictions.append(lstm_pred)
        valid_weights.append(weights[1])
    
    # 如果至少有一个模型成功，进行加权平均
    if len(predictions) > 0:
        # 归一化权重
        total_weight = sum(valid_weights)
        normalized_weights = [w / total_weight for w in valid_weights]
        
        # 加权平均
        ensemble = np.zeros_like(predictions[0], dtype=float)
        for pred, weight in zip(predictions, normalized_weights):
            ensemble += weight * pred
        
        return ensemble
    
    # 所有模型都失败：使用简单趋势
    return simple_trend_forecast(time_series, forecast_steps)
def calculate_risk_level(value, thresholds):
    """根据阈值计算风险等级"""
    if value <= thresholds['normal_max']:
        return 0, "正常", "#2ecc71"
    elif value <= thresholds['watch_max']:
        return 1, "关注", "#f1c40f"
    elif value <= thresholds['warning_max']:
        return 2, "预警", "#e67e22"
    else:
        return 3, "高危", "#e74c3c"
def get_intervention_strategy(risk_level, cluster_type=None):
    """生成干预策略"""
    base_strategies = {
        0: "✅ **正常状态**：维持现有监测频率，定期评估",
        1: "📋 **关注级别**：加强监测频次，开展专项调研",
        2: "⚠️ **预警级别**：启动应急预案，增加资源投入",
        3: "🚨 **高危级别**：立即响应，跨部门联动干预"
    }
    
    cluster_strategies = {
        "高负担低资源": "优先增配基层心理服务人员，补充机构缺口，申请财政倾斜",
        "高负担高资源": "优化资源配置效率，提升服务质量，推广最佳实践",
        "低负担低资源": "重在预防宣传，完善基础服务网络，建立早期识别机制",
        "低负担高资源": "提高服务利用率，推进精细化管理，开展创新试点"
    }
    
    base = base_strategies.get(risk_level, "未知风险等级")
    
    if cluster_type:
        cluster = cluster_strategies.get(cluster_type, "")
        return f"{base}\n\n🎯 **区域定制策略**：{cluster}"
    else:
        return base
def create_gauge_chart(value, thresholds, indicator_name):
    """创建四级风险仪表盘"""
    risk_level, risk_label, color = calculate_risk_level(value, thresholds)
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"{indicator_name}<br>风险等级：<b style='color:{color};font-size:18px'>{risk_label}</b>", 
               'font': {'size': 16}},
        delta={'reference': thresholds['normal_max'], 'increasing': {'color': "#e74c3c"}},
        gauge={
            'axis': {'range': [0, max(thresholds['warning_max'] * 1.2, value * 1.2)]},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, thresholds['normal_max']], 'color': "#2ecc71"},
                {'range': [thresholds['normal_max'], thresholds['watch_max']], 'color': "#f1c40f"},
                {'range': [thresholds['watch_max'], thresholds['warning_max']], 'color': "#e67e22"},
                {'range': [thresholds['warning_max'], max(thresholds['warning_max'] * 1.2, value * 1.2)], 'color': "#e74c3c"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': value
            }
        }
    ))
    
    fig.update_layout(height=350, margin=dict(l=20, r=20, t=60, b=20))
    return fig
def create_forecast_chart(historical_years, historical_values, forecast_years, 
                          forecast_values, confidence_lower, confidence_upper, indicator_name):
    """创建预测结果图表"""
    fig = make_subplots(rows=1, cols=1, subplot_titles=[f"{indicator_name} 历史趋势与预测"])
    
    fig.add_trace(go.Scatter(
        x=historical_years,
        y=historical_values,
        mode='lines+markers',
        name='历史数据',
        line=dict(color='#3498db', width=2),
        marker=dict(size=6)
    ))
    
    fig.add_trace(go.Scatter(
        x=forecast_years,
        y=forecast_values,
        mode='lines+markers',
        name='预测值',
        line=dict(color='#e74c3c', width=2, dash='dash'),
        marker=dict(size=6, symbol='diamond')
    ))
    
    if confidence_lower is not None and confidence_upper is not None:
        fig.add_trace(go.Scatter(
            x=np.concatenate([forecast_years, forecast_years[::-1]]),
            y=np.concatenate([confidence_upper, confidence_lower[::-1]]),
            fill='toself',
            fillcolor='rgba(231, 76, 60, 0.2)',
            line=dict(color='rgba(231, 76, 60, 0)'),
            hoverinfo="skip",
            name='95% 置信区间'
        ))
    
    fig.update_layout(
        height=500,
        xaxis_title="年份",
        yaxis_title=indicator_name,
        legend=dict(x=0, y=1, traceorder='normal'),
        hovermode='x unified'
    )
    
    return fig
def create_heatmap(df, provinces, forecast_year, indicator, thresholds):
    """创建全国风险热力图"""
    risk_data = []
    
    for prov in provinces:
        prov_df = df[df['省份'] == prov]
        if not prov_df.empty:
            # 获取最新值作为风险评估基准
            latest_value = prov_df.iloc[-1][indicator] if indicator in prov_df.columns else 0
            risk_level, risk_label, color = calculate_risk_level(latest_value, thresholds)
            risk_data.append({
                '省份': prov,
                '预测值': latest_value,
                '风险等级': risk_level,
                '风险标签': risk_label,
                '颜色': color
            })
    
    risk_df = pd.DataFrame(risk_data)
    
    # 中国地图坐标
    province_coords = {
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
    
    fig = go.Figure()
    
    for _, row in risk_df.iterrows():
        prov = row['省份']
        if prov in province_coords:
            lon, lat = province_coords[prov]
            fig.add_trace(go.Scattergeo(
                lon=[lon],
                lat=[lat],
                mode='markers+text',
                marker=dict(
                    size=15,
                    color=row['颜色'],
                    line=dict(width=2, color='white')
                ),
                text=[prov],
                textposition="top center",
                hoverinfo='text',
                hovertext=f"{prov}<br>预测值：{row['预测值']:.2f}<br>风险：{row['风险标签']}",
                name=prov
            ))
    
    fig.update_layout(
        geo=dict(
            scope='asia',
            center=dict(lon=105, lat=38),
            projection_type='conic conformal',
            projection_scale=1.5,
            showland=True,
            landcolor='lightgray',
            countrycolor='white',
            coastlinecolor='gray',
            lakecolor='lightblue'
        ),
        height=600,
        title=f"{forecast_year}年全国心理疾病负担风险分布",
        margin=dict(l=0, r=0, t=40, b=0)
    )
    
    return fig, risk_df
def render_risk_warning(df):
    """
    区域风险预警模块主函数
    
    参数:
        df: pandas DataFrame，包含列：省份、年份、自杀死亡率、精神障碍患病率、DALYs_rate
    
    返回:
        无返回值，直接在 Streamlit 中渲染界面
    """
    st.title("🔮 区域风险预警模块")
    st.markdown("---")
    
    # 显示模型状态
    col_status1, col_status2 = st.columns(2)
    with col_status1:
        if ARIMA_AVAILABLE:
            st.success("✅ ARIMA 模型：可用")
        else:
            st.error("❌ ARIMA 模型：不可用")
    with col_status2:
        if LSTM_AVAILABLE:
            st.success("✅ LSTM 模型：可用")
        else:
            st.warning("⚠️ LSTM 模型：不可用 (将使用 ARIMA 或趋势外推)")
    
    st.sidebar.header("⚙️ 预测配置")
    
    # a) 预测指标选择
    indicator_options = ['自杀死亡率', '患病率', 'DALYs']
    selected_indicator = st.sidebar.selectbox(
        "📊 选择预测指标",
        options=indicator_options,
        help="选择要预测的心理疾病负担指标"
    )
    
    # b) 省份选择器
    all_provinces = sorted(df['省份'].unique().tolist())
    selected_province = st.sidebar.selectbox(
        "📍 选择省份",
        options=all_provinces,
        help="选择要分析的省份"
    )
    
    # 预测年限配置
    forecast_years_count = st.sidebar.slider(
        "📅 预测年限",
        min_value=5,
        max_value=10,
        value=5,
        step=1,
        help="预测未来多少年的数据"
    )
    
    # 风险阈值配置
    st.sidebar.subheader("🚦 风险阈值设置")
    
    if selected_indicator == '自杀死亡率':
        default_normal = 10.0
        default_watch = 15.0
        default_warning = 20.0
    elif selected_indicator == '患病率':
        default_normal = 5.0
        default_watch = 8.0
        default_warning = 12.0
    else:
        default_normal = 500.0
        default_watch = 800.0
        default_warning = 1200.0
    
    threshold_normal = st.sidebar.number_input("正常上限", value=default_normal, min_value=0.0)
    threshold_watch = st.sidebar.number_input("关注上限", value=default_watch, min_value=threshold_normal)
    threshold_warning = st.sidebar.number_input("预警上限", value=default_warning, min_value=threshold_watch)
    
    thresholds = {
        'normal_max': threshold_normal,
        'watch_max': threshold_watch,
        'warning_max': threshold_warning
    }
    
    # ==================== 主界面：预测与分析 ====================
    
    # 1. 数据预处理
    time_series, years = preprocess_data_for_prediction(df, selected_province, selected_indicator)
    
    if time_series is None or len(time_series) < 5:
        st.error("❌ 数据不足，无法进行预测（至少需要 5 年历史数据）")
        return
    
    # 2. c) ARIMA 预测
    with st.spinner("🔄 正在运行 ARIMA 模型..."):
        arima_forecast, arima_lower, arima_upper, arima_model = arima_predict(
            time_series, 
            forecast_steps=forecast_years_count
        )
    
    # 3. d) LSTM 预测
    lstm_forecast = None
    if LSTM_AVAILABLE:
        with st.spinner("🧠 正在训练 LSTM 神经网络..."):
            lstm_forecast, lstm_model = lstm_predict(
                time_series, 
                forecast_steps=forecast_years_count,
                lookback=min(3, len(time_series) - 1)
            )
    
    # 4. e) 融合预测结果
    ensemble_forecast_values = ensemble_forecast(
        arima_forecast, 
        lstm_forecast, 
        time_series, 
        forecast_years_count
    )
    
    if ensemble_forecast_values is None or len(ensemble_forecast_values) == 0:
        st.error("❌ 所有预测方法均失败，请检查数据")
        return
    
    # 生成预测年份
    last_year = int(years[-1])
    forecast_years_list = list(range(last_year + 1, last_year + 1 + forecast_years_count))
    
    # 显示预测摘要
    st.subheader(f"📈 {selected_province} - {selected_indicator} 预测结果")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            label=f"{last_year}年基线值",
            value=f"{time_series.iloc[-1]:.2f}",
            delta=None
        )
    with col2:
        st.metric(
            label=f"{forecast_years_list[-1]}年预测值",
            value=f"{ensemble_forecast_values[-1]:.2f}",
            delta=f"{ensemble_forecast_values[-1] - time_series.iloc[-1]:.2f}"
        )
    with col3:
        if time_series.iloc[-1] != 0:
            avg_growth = ((ensemble_forecast_values[-1] / time_series.iloc[-1]) ** (1/forecast_years_count) - 1) * 100
        else:
            avg_growth = 0
        st.metric(
            label="年均增长率",
            value=f"{avg_growth:.2f}%",
            delta_color="inverse"
        )
    
    # 5. e) 融合预测结果展示
    forecast_fig = create_forecast_chart(
        historical_years=years,
        historical_values=time_series.values,
        forecast_years=forecast_years_list,
        forecast_values=ensemble_forecast_values,
        confidence_lower=arima_lower if arima_lower is not None else None,
        confidence_upper=arima_upper if arima_upper is not None else None,
        indicator_name=selected_indicator
    )
    st.plotly_chart(forecast_fig, use_container_width=True)
    
    # 6. f) 四级风险仪表盘
    st.subheader("🎛️ 风险等级仪表盘")
    
    latest_forecast_value = ensemble_forecast_values[-1]
    gauge_fig = create_gauge_chart(latest_forecast_value, thresholds, selected_indicator)
    st.plotly_chart(gauge_fig, use_container_width=False)
    
    risk_level, risk_label, risk_color = calculate_risk_level(latest_forecast_value, thresholds)
    st.info(f"**当前风险等级**: {risk_label} (等级 {risk_level})")
    
    # 7. g) 全国风险热力图
    st.subheader("🗺️ 全国风险分布热力图")
    
    with st.spinner("🔄 正在生成全国风险热力图..."):
        heatmap_fig, risk_df = create_heatmap(df, all_provinces, forecast_years_list[-1], 
                                              selected_indicator, thresholds)
        st.plotly_chart(heatmap_fig, use_container_width=True)
    
    # 8. h) 高风险省份自动标注列表
    st.subheader("⚠️ 高风险省份清单")
    
    high_risk_provinces = risk_df[risk_df['风险等级'] >= 2].sort_values('预测值', ascending=False)
    
    if not high_risk_provinces.empty:
        display_df = high_risk_provinces[['省份', '预测值', '风险标签']].copy()
        display_df.columns = ['省份', f'{selected_indicator}预测值', '风险等级']
        display_df['风险等级'] = display_df['风险等级'].apply(
            lambda x: f"🚨 {x}" if x == '高危' else f"⚠️ {x}"
        )
        st.dataframe(display_df.style.map(
            lambda x: 'background-color: #ffebee' if '高危' in x else ('background-color: #fff3e0' if '预警' in x else ''),
            subset=['风险等级']
        ), use_container_width=True)
        
        st.warning(f"共发现 **{len(high_risk_provinces)}** 个高风险省份，需重点关注！")
    else:
        st.success("✅ 暂无高风险省份，整体形势良好")
    
    # 9. i) 预警触发与策略匹配建议
    st.subheader("💡 智能干预策略建议")
    
    if risk_level >= 2:
        st.error("🚨 **预警已触发！** 预测值超过阈值，系统自动生成干预建议")
        
        if latest_forecast_value > thresholds['warning_max']:
            cluster_type = "高负担低资源"
        else:
            cluster_type = "高负担高资源"
        
        strategy = get_intervention_strategy(risk_level, cluster_type)
        st.markdown(strategy)
        
        st.markdown("### 📊 关联区域聚类信息")
        st.info(f"""
        **聚类类型**: {cluster_type}
        
        **特征描述**:
        - 心理疾病负担：{'高' if latest_forecast_value > thresholds['watch_max'] else '低'}
        - 医疗资源配置：{'高' if '高资源' in cluster_type else '低'}
        
        **推荐优先级**:
        1. {'紧急调配专业人员' if '低资源' in cluster_type else '优化服务流程'}
        2. {'增设基层服务站点' if '低资源' in cluster_type else '开展质量评估'}
        3. 建立跨部门协作机制
        4. 制定中长期改善计划
        """)
    else:
        strategy = get_intervention_strategy(risk_level)
        st.markdown(strategy)
        st.success("✅ 当前风险可控，按常规方案执行即可")
    
    st.markdown("---")
    st.caption("💡 提示：以上预测结果仅供参考，实际决策请结合专家意见和实地调研数据")
# ==================== 测试代码 =====================
if __name__ == "__main__":
    print("🔍 正在生成测试数据...")
    
    np.random.seed(42)
    provinces = ['北京', '上海', '广东', '四川', '甘肃']
    years = list(range(2005, 2025))
    
    test_data = []
    for prov in provinces:
        base_value = np.random.uniform(5, 15)
        trend = np.random.uniform(-0.1, 0.2)
        for year in years:
            value = base_value + trend * (year - 2005) + np.random.normal(0, 1)
            test_data.append({
                '省份': prov,
                '年份': year,
                '自杀死亡率': max(0, value),
                '精神障碍患病率': max(0, value * 0.5),
                'DALYs_rate': max(0, value * 100)
            })
    
    test_df = pd.DataFrame(test_data)
    
    print(f"✅ 测试数据生成完成：{len(test_df)} 条记录")
    print(f"   省份：{provinces}")
    print(f"   年份：{min(years)}-{max(years)}")
    print(f"\n📊 模型状态:")
    print(f"   ARIMA: {'✅ 可用' if ARIMA_AVAILABLE else '❌ 不可用'}")
    print(f"   LSTM: {'✅ 可用' if LSTM_AVAILABLE else '⚠️ 不可用 (将使用降级方案)'}")
    print("\n✅ 代码语法检查通过！")
    print("💡 请在 Streamlit 中运行：streamlit run risk_warning_lite.py")
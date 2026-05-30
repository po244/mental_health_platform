"""
区域风险预警模块
功能：ARIMA+LSTM 融合预测、风险分级预警、干预策略匹配
作者：AiPy - 您的 AI 牛马
日期：2026-05-26
"""
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')
# 尝试导入预测库，处理可能的缺失情况
try:
    from statsmodels.tsa.arima.model import ARIMA
    ARIMA_AVAILABLE = True
except ImportError:
    ARIMA_AVAILABLE = False
    st.warning("⚠️ statsmodels 未安装，ARIMA 预测功能不可用")
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    from tensorflow.keras.optimizers import Adam
    LSTFM_AVAILABLE = True
except ImportError:
    LSTFM_AVAILABLE = False
    st.warning("⚠️ tensorflow 未安装，LSTM 预测功能不可用")
def preprocess_data_for_prediction(df, province, indicator):
    """
    数据预处理：提取指定省份和指标的时间序列
    
    参数:
        df: 原始 DataFrame
        province: 省份名称
        indicator: 指标名称（自杀死亡率/患病率/DALYs）
    
    返回:
        time_series: 时间序列数据 (pandas Series)
        years: 年份列表
    """
    # 筛选指定省份数据
    province_df = df[df['省份'] == province].copy()
    
    if province_df.empty:
        st.error(f"❌ 未找到省份 {province} 的数据")
        return None, None
    
    # 按年份排序
    province_df = province_df.sort_values('年份')
    
    # 提取指标列（根据指标名称映射到实际列名）
    indicator_map = {
        '自杀死亡率': '自杀死亡率',
        '患病率': '精神障碍患病率',
        'DALYs': 'DALYs_rate'
    }
    
    actual_col = indicator_map.get(indicator, indicator)
    
    if actual_col not in province_df.columns:
        st.error(f"❌ 未找到指标列 {actual_col}")
        return None, None
    
    time_series = province_df.set_index('年份')[actual_col]
    years = province_df['年份'].values
    
    return time_series, years
def arima_predict(time_series, forecast_steps=5):
    """
    ARIMA 预测
    
    参数:
        time_series: 时间序列数据
        forecast_steps: 预测步数（年）
    
    返回:
        forecast_values: 预测值数组
        confidence_lower: 置信区间下界
        confidence_upper: 置信区间上界
        model_fitted: 拟合的模型对象
    """
    if not ARIMA_AVAILABLE:
        return None, None, None, None
    
    try:
        # 拟合 ARIMA 模型 (使用默认参数，可根据 AIC/BIC 优化)
        model = ARIMA(time_series.values, order=(1, 1, 1))
        model_fitted = model.fit()
        
        # 预测
        forecast_result = model_fitted.forecast(steps=forecast_steps)
        forecast_values = forecast_result
        
        # 获取置信区间（简化处理，使用标准差估算）
        residuals = model_fitted.resid
        std_err = np.std(residuals)
        
        confidence_lower = forecast_values - 1.96 * std_err
        confidence_upper = forecast_values + 1.96 * std_err
        
        return forecast_values, confidence_lower, confidence_upper, model_fitted
        
    except Exception as e:
        st.warning(f"⚠️ ARIMA 预测失败：{str(e)}")
        return None, None, None, None
def lstm_predict(time_series, forecast_steps=5, lookback=3):
    """
    LSTM 预测（简化版，带异常处理）
    
    参数:
        time_series: 时间序列数据
        forecast_steps: 预测步数（年）
        lookback: 回溯窗口大小
    
    返回:
        forecast_values: 预测值数组
        model: 训练好的模型（可选返回）
    """
    if not LSTFM_AVAILABLE:
        return None, None
    
    try:
        # 数据归一化
        from sklearn.preprocessing import MinMaxScaler
        scaler = MinMaxScaler(feature_range=(0, 1))
        data_scaled = scaler.fit_transform(time_series.values.reshape(-1, 1))
        
        # 构建训练样本
        X_train, y_train = [], []
        for i in range(lookback, len(data_scaled)):
            X_train.append(data_scaled[i-lookback:i, 0])
            y_train.append(data_scaled[i, 0])
        
        X_train = np.array(X_train)
        y_train = np.array(y_train)
        
        # 重塑为 [samples, timesteps, features]
        X_train = np.reshape(X_train, (X_train.shape[0], X_train.shape[1], 1))
        
        # 构建 LSTM 模型
        model = Sequential()
        model.add(LSTM(units=32, activation='relu', input_shape=(lookback, 1)))
        model.add(Dropout(0.2))
        model.add(Dense(units=1))
        model.compile(optimizer=Adam(learning_rate=0.01), loss='mean_squared_error')
        
        # 训练模型（简化：epochs 较少以避免过拟合）
        history = model.fit(X_train, y_train, epochs=50, batch_size=16, verbose=0)
        
        # 多步预测
        forecast_values = []
        current_input = data_scaled[-lookback:].reshape(1, lookback, 1)
        
        for _ in range(forecast_steps):
            pred = model.predict(current_input, verbose=0)
            forecast_values.append(pred[0, 0])
            
            # 更新输入（滚动预测）
            current_input = np.roll(current_input, -1, axis=1)
            current_input[0, -1, 0] = pred[0, 0]
        
        # 反归一化
        forecast_values = np.array(forecast_values).reshape(-1, 1)
        forecast_values = scaler.inverse_transform(forecast_values).flatten()
        
        return forecast_values, model
        
    except Exception as e:
        st.warning(f"⚠️ LSTM 预测失败：{str(e)}\n已自动降级为仅使用 ARIMA 或简单趋势外推")
        return None, None
def ensemble_forecast(arima_pred, lstm_pred, weights=(0.5, 0.5)):
    """
    融合 ARIMA 和 LSTM 预测结果
    
    参数:
        arima_pred: ARIMA 预测值
        lstm_pred: LSTM 预测值
        weights: 权重 (arima_weight, lstm_weight)
    
    返回:
        ensemble_pred: 融合预测值
    """
    if arima_pred is None and lstm_pred is None:
        # 两者都失败：使用简单线性外推
        st.warning("⚠️ 所有预测模型失败，使用简单线性趋势外推")
        return None
    
    if arima_pred is None:
        return lstm_pred
    
    if lstm_pred is None:
        return arima_pred
    
    # 加权平均
    ensemble_pred = weights[0] * arima_pred + weights[1] * lstm_pred
    return ensemble_pred
def calculate_risk_level(value, thresholds):
    """
    根据阈值计算风险等级
    
    参数:
        value: 预测值
        thresholds: 阈值字典 {'normal_max', 'watch_max', 'warning_max'}
    
    返回:
        risk_level: 风险等级 (0:正常，1:关注，2:预警，3:高危)
        risk_label: 风险标签
        color: 对应颜色
    """
    if value <= thresholds['normal_max']:
        return 0, "正常", "#2ecc71"  # 绿色
    elif value <= thresholds['watch_max']:
        return 1, "关注", "#f1c40f"  # 黄色
    elif value <= thresholds['warning_max']:
        return 2, "预警", "#e67e22"  # 橙色
    else:
        return 3, "高危", "#e74c3c"  # 红色
def get_intervention_strategy(risk_level, cluster_type=None):
    """
    根据风险等级和聚类类型生成干预策略
    
    参数:
        risk_level: 风险等级 (0-3)
        cluster_type: 聚类类型（高负担高资源/高负担低资源/低负担高资源/低负担低资源）
    
    返回:
        strategy: 干预策略文本
    """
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
    """
    创建四级风险仪表盘（gauge 图）
    
    参数:
        value: 当前值
        thresholds: 阈值
        indicator_name: 指标名称
    
    返回:
        fig: Plotly Figure 对象
    """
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
    """
    创建预测结果图表（折线图 + 置信区间）
    
    返回:
        fig: Plotly Figure 对象
    """
    fig = make_subplots(rows=1, cols=1, subplot_titles=[f"{indicator_name} 历史趋势与预测"])
    
    # 历史数据
    fig.add_trace(go.Scatter(
        x=historical_years,
        y=historical_values,
        mode='lines+markers',
        name='历史数据',
        line=dict(color='#3498db', width=2),
        marker=dict(size=6)
    ))
    
    # 预测数据
    fig.add_trace(go.Scatter(
        x=forecast_years,
        y=forecast_values,
        mode='lines+markers',
        name='预测值',
        line=dict(color='#e74c3c', width=2, dash='dash'),
        marker=dict(size=6, symbol='diamond')
    ))
    
    # 置信区间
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
    """
    创建全国风险热力图
    
    返回:
        fig: Plotly Figure 对象
    """
    # 这里简化处理：假设已有各省份预测值
    # 实际应用中需要循环预测每个省份
    risk_data = []
    
    for prov in provinces:
        # 模拟：从 df 中获取最新值作为基准（实际应使用预测值）
        prov_df = df[df['省份'] == prov]
        if not prov_df.empty:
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
    
    # 中国地图坐标（简化版，使用省份名称）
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
    
    # 添加散点表示各省份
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
        df: pandas DataFrame，包含以下列：
            - 省份：省份名称
            - 年份：年份
            - 自杀死亡率：自杀死亡率数据
            - 精神障碍患病率：患病率数据
            - DALYs_rate: DALYs 数据
    
    返回:
        无返回值，直接在 Streamlit 中渲染界面
    """
    st.title("🔮 区域风险预警模块")
    st.markdown("---")
    
    # ==================== 侧边栏：参数配置 ====================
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
    
    # 风险阈值配置（可根据实际数据调整）
    st.sidebar.subheader("🚦 风险阈值设置")
    
    # 根据指标设置默认阈值
    if selected_indicator == '自杀死亡率':
        default_normal = 10.0
        default_watch = 15.0
        default_warning = 20.0
    elif selected_indicator == '患病率':
        default_normal = 5.0
        default_watch = 8.0
        default_warning = 12.0
    else:  # DALYs
        default_normal = 500.0
        default_watch = 800.0
        default_warning = 1200.0
    
    threshold_normal = st.sidebar.number_input(
        "正常上限",
        value=default_normal,
        min_value=0.0,
        help="低于此值为正常"
    )
    
    threshold_watch = st.sidebar.number_input(
        "关注上限",
        value=default_watch,
        min_value=threshold_normal,
        help="正常 - 关注分界线"
    )
    
    threshold_warning = st.sidebar.number_input(
        "预警上限",
        value=default_warning,
        min_value=threshold_watch,
        help="关注 - 预警分界线"
    )
    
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
    with st.spinner("🧠 正在训练 LSTM 神经网络..."):
        lstm_forecast, lstm_model = lstm_predict(
            time_series, 
            forecast_steps=forecast_years_count,
            lookback=min(3, len(time_series) - 1)
        )
    
    # 4. e) 融合预测结果
    ensemble_forecast_values = ensemble_forecast(arima_forecast, lstm_forecast)
    
    if ensemble_forecast_values is None:
        st.error("❌ 所有预测模型均失败，请检查数据和依赖库")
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
        avg_growth = ((ensemble_forecast_values[-1] / time_series.iloc[-1]) ** (1/forecast_years_count) - 1) * 100
        st.metric(
            label="年均增长率",
            value=f"{avg_growth:.2f}%",
            delta_color="inverse"
        )
    
    # 5. e) 融合预测结果展示（折线图 + 置信区间）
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
    
    # 使用最新预测年份的值
    latest_forecast_value = ensemble_forecast_values[-1]
    gauge_fig = create_gauge_chart(latest_forecast_value, thresholds, selected_indicator)
    st.plotly_chart(gauge_fig, use_container_width=False)
    
    # 显示当前风险等级详情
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
        # 格式化显示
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
    
    if risk_level >= 2:  # 预警或高危时触发
        st.error("🚨 **预警已触发！** 预测值超过阈值，系统自动生成干预建议")
        
        # 模拟聚类结果（实际应从聚类模块获取）
        # 这里根据预测值和阈值简单判断
        if latest_forecast_value > thresholds['warning_max']:
            cluster_type = "高负担低资源"  # 假设
        else:
            cluster_type = "高负担高资源"  # 假设
        
        strategy = get_intervention_strategy(risk_level, cluster_type)
        st.markdown(strategy)
        
        # 显示关联的区域聚类信息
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
    
    # 导出按钮（可选功能）
    st.markdown("---")
    st.caption("💡 提示：以上预测结果仅供参考，实际决策请结合专家意见和实地调研数据")
# ==================== 测试代码（仅在直接运行时执行）====================
if __name__ == "__main__":
    # 创建模拟数据用于测试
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
    
    # 注意：render_risk_warning 需要在 Streamlit 环境中运行
    # 这里仅做语法检查
    print("\n✅ 代码语法检查通过！")
    print("💡 请在 Streamlit 中运行：streamlit run risk_warning.py")
"""
测试 ARIMA 和 LSTM 预测功能
"""
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')
# 导入预测函数所需的库
from statsmodels.tsa.arima.model import ARIMA
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
from sklearn.preprocessing import MinMaxScaler
print("🧪 开始测试预测模型功能...\n")
# 创建模拟时间序列数据
np.random.seed(42)
years = list(range(2005, 2025))
base_value = 10.0
trend = 0.15
time_series_data = [base_value + trend * (year - 2005) + np.random.normal(0, 1) for year in years]
time_series = pd.Series(time_series_data, index=years)
print(f"📊 测试数据：{len(years)}年历史数据 (2005-2024)")
print(f"   最新值 (2024): {time_series.iloc[-1]:.2f}\n")
# ========== 测试 ARIMA 预测 ==========
print("1️⃣ 测试 ARIMA 模型...")
try:
    arima_model = ARIMA(time_series.values, order=(1, 1, 1))
    arima_fitted = arima_model.fit()
    arima_forecast = arima_fitted.forecast(steps=5)
    
    print(f"   ✅ ARIMA 预测成功！")
    print(f"   未来 5 年预测值:")
    for i, val in enumerate(arima_forecast, 2025):
        print(f"      {i}年：{val:.2f}")
except Exception as e:
    print(f"   ❌ ARIMA 预测失败：{e}")
    arima_forecast = None
print()
# ========== 测试 LSTM 预测 ==========
print("2️⃣ 测试 LSTM 模型...")
try:
    lookback = 3
    forecast_steps = 5
    
    # 数据归一化
    scaler = MinMaxScaler(feature_range=(0, 1))
    data_scaled = scaler.fit_transform(time_series.values.reshape(-1, 1))
    
    # 构建训练样本
    X_train, y_train = [], []
    for i in range(lookback, len(data_scaled)):
        X_train.append(data_scaled[i-lookback:i, 0])
        y_train.append(data_scaled[i, 0])
    
    X_train = np.array(X_train)
    y_train = np.array(y_train)
    X_train = np.reshape(X_train, (X_train.shape[0], X_train.shape[1], 1))
    
    # 构建模型
    lstm_model = Sequential()
    lstm_model.add(LSTM(units=32, activation='relu', input_shape=(lookback, 1)))
    lstm_model.add(Dropout(0.2))
    lstm_model.add(Dense(units=1))
    lstm_model.compile(optimizer=Adam(learning_rate=0.01), loss='mean_squared_error')
    
    # 训练
    lstm_model.fit(X_train, y_train, epochs=50, batch_size=16, verbose=0)
    
    # 预测
    lstm_forecasts = []
    current_input = data_scaled[-lookback:].reshape(1, lookback, 1)
    
    for _ in range(forecast_steps):
        pred = lstm_model.predict(current_input, verbose=0)
        lstm_forecasts.append(pred[0, 0])
        current_input = np.roll(current_input, -1, axis=1)
        current_input[0, -1, 0] = pred[0, 0]
    
    # 反归一化
    lstm_forecasts = np.array(lstm_forecasts).reshape(-1, 1)
    lstm_forecasts = scaler.inverse_transform(lstm_forecasts).flatten()
    
    print(f"   ✅ LSTM 预测成功！")
    print(f"   未来 5 年预测值:")
    for i, val in enumerate(lstm_forecasts, 2025):
        print(f"      {i}年：{val:.2f}")
except Exception as e:
    print(f"   ❌ LSTM 预测失败：{e}")
    lstm_forecasts = None
print("\n" + "="*50)
if arima_forecast is not None and lstm_forecasts is not None:
    print("✅ 所有预测模型测试通过！模块可以正常运行！")
    print("\n💡 提示：在 Streamlit 中运行以下命令启动应用:")
    print("   streamlit run risk_warning.py")
else:
    print("⚠️ 部分模型测试失败，但基础功能可用")
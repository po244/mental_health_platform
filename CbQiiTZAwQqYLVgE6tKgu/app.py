"""
全国心理健康宏观治理决策支持平台
================================================
定位：面向卫健管理部门、基层心理服务机构、高校/科研单位
核心功能：宏观趋势监测、区域风险预警、资源匹配评估、分类治理策略、影响因素分析、普惠模拟服务
技术栈：Streamlit + Plotly + Pandas + Scikit-learn + Statsmodels
作者：AiPy
日期：2026-05-26
"""
import sys
import os
# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import streamlit as st
st.set_page_config(
    page_title="全国心理健康宏观治理平台",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)
import pandas as pd
import numpy as np
# 导入各模块
from macro_trend_monitoring import render_macro_trend_monitoring
from risk_warning import render_risk_warning
from resource_matching import render_resource_matching
from governance_strategy import render_governance_strategy
from factor_analysis import render_factor_analysis
from digital_service import render_digital_service
# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 28px;
        font-weight: bold;
        text-align: center;
        margin-bottom: 20px;
        color: #2c3e50;
    }
    .sub-header {
        font-size: 22px;
        color: #34495e;
        margin-bottom: 15px;
    }
    .stMetric {
        background-color: rgba(255, 255, 255, 0.8);
        padding: 10px;
        border-radius: 5px;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #FFB6C1 0%, #FFFACD 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #FFB6C1 0%, #FFFACD 50%, #FFE4B5 100%);
        min-height: 100vh;
    }
    .block-container {
        background-color: rgba(255, 255, 255, 0.7);
        border-radius: 10px;
        padding: 20px;
    }
</style>
""", unsafe_allow_html=True)
@st.cache_data
def load_data():
    """加载数据（缓存）"""
    try:
        df = pd.read_csv('data/mental_health_burden.csv')
        return df, True
    except FileNotFoundError:
        st.error("❌ 数据文件未找到！请先运行 generate_data.py 生成数据")
        return None, False
def render_home(df):
    """平台首页"""
    st.subheader("🎯 平台定位")
    st.markdown("""
    本平台面向**卫健管理部门、基层心理服务机构、高校/科研单位**，提供：
    - 📊 **宏观治理数据支撑**：全国/省份心理疾病负担时空趋势监测
    - 🔮 **科学风险预警**：ARIMA + LSTM融合时间序列预测，四级分级预警
    - ⚖️ **精准资源调配**：负担-资源匹配系数计算，四类区域聚类
    - 📋 **分类治理方案**：差异化干预策略自动生成，支持报告导出
    - 📈 **实证决策依据**：双向固定效应模型，量化影响因素
    - 🧠 **普惠服务入口**：模拟个人心理健康测评，展示数字化潜力
    """)
    
    st.markdown("---")
    
    st.subheader("🚀 核心功能模块导航")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("""
        ### 📊 宏观趋势监测
        - 全国31省份2005-2024数据
        - 折线图/热力图/地理分布图
        - 多维度时空特征分析
        - 支持切换查询全国/区域/省份
        """)
    with col2:
        st.warning("""
        ### 🔮 区域风险预警
        - **ARIMA + LSTM融合预测**
        - 预测未来5-10年负担趋势
        - 四级风险分级预警
        - 高风险区域自动识别标注
        """)
    with col3:
        st.success("""
        ### ⚖️ 资源匹配评估
        - 负担/资源匹配系数计算
        - K-means四类区域聚类
        - 资源缺口量化分析
        - 供需失衡报表导出
        """)
    
    col4, col5, col6 = st.columns(3)
    with col4:
        st.success("""
        ### 📋 分类治理策略
        - 四类区域差异化策略
        - 监测-预警-配置-干预闭环
        - 一键生成治理建议报告
        - 支持下载导出
        """)
    with col5:
        st.info("""
        ### 📈 影响因素分析
        - 双向固定效应回归模型
        - 量化社会经济影响强度
        - 核心结论实证检验
        - 决策支撑可视化
        """)
    with col6:
        st.warning("""
        ### 🧠 普惠心理服务
        - 个人心理健康测评入口
        - 个性化干预建议生成
        - 演示数字化服务潜力
        - 非核心功能·模拟性质
        """)
    
    st.markdown("---")
    
    st.subheader("📊 当前数据概览")
    latest_year = df['year'].max()
    latest_df = df[df['year'] == latest_year]
    
    mcol1, mcol2, mcol3, mcol4 = st.columns(4)
    with mcol1:
        avg_suicide = latest_df['suicide_rate'].mean()
        st.metric(f"{latest_year}年平均自杀死亡率", f"{avg_suicide:.2f}/10万")
    with mcol2:
        avg_prevalence = latest_df['prevalence'].mean()
        st.metric(f"{latest_year}年平均精神障碍患病率", f"{avg_prevalence:.2f}%")
    with mcol3:
        avg_daly = latest_df['daly'].mean()
        st.metric(f"{latest_year}年平均DALYs", f"{avg_daly:.0f}/10万")
    with mcol4:
        avg_psych = latest_df['psychiatrists_per_100k'].mean()
        st.metric(f"{latest_year}年平均精神科医师", f"{avg_psych:.2f}/10万")
    
    st.markdown("---")
    
    st.subheader("📋 使用指南")
    st.markdown("""
    1. 在左侧边栏选择功能模块
    2. 根据模块需求配置参数
    3. 查看分析结果和可视化图表
    4. 按需导出报告、表格、图表
    5. 基于分析结果制定科学决策
    
    > 💡 提示：所有图表均支持交互式操作（缩放、平移、下载等）
    """)
def render_about():
    """关于页面"""
    st.subheader("ℹ️ 关于平台")
    st.markdown("""
    **全国心理健康宏观治理决策支持平台**
    
    ### 🎯 平台特色
    
    1. **数据驱动决策**：基于20年平衡面板数据，科学支撑宏观政策制定
    2. **完整治理闭环**：从监测 → 预警 → 配置 → 干预，全流程覆盖
    3. **交互式可视化**：Streamlit + Plotly 打造响应式交互体验
    4. **科学预测模型**：ARIMA + LSTM融合预测，提高预测准确率
    5. **分类精准施策**：基于聚类的差异化干预策略自动生成
    
    ### 🛠️ 技术架构
    
    - 前端框架：Streamlit
    - 可视化：Plotly
    - 数据分析：Pandas, NumPy, Scikit-learn
    - 时间序列：ARIMA + LSTM 融合模型
    - 统计模型：双向固定效应面板回归
    
    ### 📄 数据说明
    
    当前平台使用模拟平衡面板数据（2005-2024，全国31省份），实际使用可替换为真实监测数据。
    """)
def main():
    """主函数"""
    st.markdown('<h1 class="main-header">🧠 全国心理健康宏观治理决策支持平台</h1>', unsafe_allow_html=True)
    
    st.sidebar.title("🧠 导航菜单")
    
    # 加载数据
    df, success = load_data()
    if not success:
        return
    
    # 显示数据概览
    st.sidebar.markdown("---")
    st.sidebar.info(f"""
    **数据集概览**:
    - 时间跨度: {df['year'].min()} - {df['year'].max()}
    - 覆盖省份: {df['province'].nunique()}
    """)
    
    # 导航选择
    modules = {
        "🏠 平台首页": "home",
        "📊 宏观趋势监测": "trend",
        "🔮 区域风险预警": "warning",
        "⚖️ 资源匹配评估": "resource",
        "📋 分类治理策略": "strategy",
        "📈 影响因素分析": "factor",
        "🧠 普惠心理服务(模拟)": "digital",
        "ℹ️ 关于平台": "about"
    }
    
    selected_module_label = st.sidebar.radio("选择功能模块", list(modules.keys()))
    selected_module = modules[selected_module_label]
    
    st.markdown("---")
    
    # 根据选择渲染对应模块
    if selected_module == "home":
        render_home(df)
    elif selected_module == "trend":
        render_macro_trend_monitoring(df)
    elif selected_module == "warning":
        render_risk_warning(df)
    elif selected_module == "resource":
        render_resource_matching(df)
    elif selected_module == "strategy":
        render_governance_strategy(df)
    elif selected_module == "factor":
        render_factor_analysis(df)
    elif selected_module == "digital":
        render_digital_service()
    elif selected_module == "about":
        render_about()
if __name__ == "__main__":
    main()
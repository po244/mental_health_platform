"""
影响因素分析模块
功能：
- 相关性分析
- 双向固定效应面板回归
- 结果可视化
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from linearmodels import PanelOLS, RandomEffects, compare
from linearmodels.panel import RandomEffects
import statsmodels.api as sm
def render_factor_analysis(df):
    st.subheader("📈 影响因素分析")
    st.markdown("基于双向固定效应模型分析社会经济因素对心理健康负担的影响")
    # 准备数据
    df_panel = df.copy()
    df_panel = df_panel.set_index(['province', 'year'])
    # 变量选择
    st.markdown("### 变量选择")
    col1, col2 = st.columns(2)
    with col1:
        dependent_options = {
            'suicide_rate': '自杀死亡率',
            'prevalence': '精神障碍患病率',
            'daly': 'DALYs疾病负担'
        }
        dep_var = st.selectbox("选择因变量（被解释变量：心理健康负担）",
                              list(dependent_options.keys()),
                              format_func=lambda x: dependent_options[x])
    with col2:
        st.markdown("选择解释变量（影响因素）：")
        expl_vars = {
            'gdp_per_capita': '人均GDP',
            'aging_rate': '人口老龄化率',
            'health_expenditure': '卫生总费用占GDP比例',
            'unemployment_rate': '失业率',
            'psychiatrists_per_100k': '精神科医师密度',
            'mental_beds_per_10k': '精神床位密度'
        }
        selected_expl = []
        for key, name in expl_vars.items():
            if st.checkbox(name, value=True):
                selected_expl.append(key)
    if len(selected_expl) < 1:
        st.warning("请至少选择一个解释变量")
        return
    st.markdown("---")
    # 相关性矩阵
    st.markdown("### 📊 变量相关性热力图")
    all_vars = [dep_var] + selected_expl
    corr_df = df_panel[all_vars].corr()
    fig = px.imshow(corr_df, text_auto='.2f', aspect='auto',
                    color_continuous_scale='RdBu_r',
                    range_color=[-1, 1],
                    labels=dict(color='相关系数'),
                    title=f'变量皮尔逊相关系数矩阵')
    fig.update_layout(height=550)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("---")
    # 模型构建与回归
    st.markdown("### 📋 双向固定效应回归结果")
    # 构建模型
    X = df_panel[selected_expl].copy()
    y = df_panel[dep_var].copy()
    # 添加常数项
    X = sm.add_constant(X)
    # 双向固定效应
    model = PanelOLS(y, X, entity_effects=True, time_effects=True)
    results = model.fit(cov_type='clustered', cluster_entity=True)
    # 结果表格
    params_df = pd.DataFrame({
        '系数': results.params.round(4),
        '标准误': results.std_errors.round(4),
        't统计量': results.tstats.round(4),
        'p值': results.pvalues.round(4),
    })
    # 重新映射名称
    name_map = {**dependent_options, **expl_vars}
    params_df = params_df.rename(index=name_map)
    st.dataframe(params_df.style.map(
        lambda x: 'background-color: #e6f9e6' if x < 0.05 else '', subset=['p值']
    ), use_container_width=True)
    st.info(f"模型R² (within): {results.rsquared_within:.4f} | 观测数: {results.nobs}")
    st.markdown("---")
    # 系数可视化
    st.markdown("### 🎯 回归系数可视化")
    coefs = results.params.drop('const') if 'const' in results.params else results.params
    se = results.std_errors.drop('const') if 'const' in results.std_errors else results.std_errors
    names = [name_map[c] for c in coefs.index]
    values = coefs.values
    ci_low = (coefs - 1.96 * se).values
    ci_high = (coefs + 1.96 * se).values
    df_coef = pd.DataFrame({
        '变量': names,
        '系数': values,
        'ci_low': ci_low,
        'ci_high': ci_high
    }).sort_values('系数', ascending=False)
    fig = px.scatter(df_coef, x='系数', y='变量', error_x=None,
                     error_x_minus=None, error_x_max=None,
                     error_y=None,
                     title='回归系数与95%置信区间',
                     labels={'系数': '回归系数（正值表示增加负担，负值表示减轻负担）'},
                     template='plotly_white', height=400)
    for i, row in df_coef.iterrows():
        fig.add_trace(go.Scatter(
            x=[row['ci_low'], row['ci_high']],
            y=[row['变量'], row['变量']],
            mode='lines', line=dict(color='gray'),
            showlegend=False
        ))
    fig.add_trace(go.Scatter(
        x=df_coef['系数'], y=df_coef['变量'],
        mode='markers', marker=dict(size=8, color='#1f77b4'),
        showlegend=False
    ))
    fig.add_vline(x=0, line_dash='dash', line_color='red')
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("---")
    # 模型解读
    st.markdown("### 📖 结果解读")
    st.markdown("""
    1. **系数符号**：正系数 → 该因素增加会导致心理健康负担增加；负系数 → 该因素增加会减轻心理健康负担
    2. **统计显著性**：p值 < 0.05 表示该因素在5%显著性水平下统计显著，可以认为有真实影响
    3. **双向固定效应**：模型控制了省份固定效应（不随时间变化的省份异质性）和时间固定效应（不随省份变化的时间冲击），得到的系数更可信
    > 💡 提示：如果结果不显著，可以尝试去掉一些不相关的变量重新拟合，或者更换因变量看看结果是否稳定
    """)
    # 展示模型详情
    with st.expander("查看完整模型拟合结果"):
        st.code(str(results))
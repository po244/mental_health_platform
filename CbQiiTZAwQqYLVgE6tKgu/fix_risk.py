with open('risk_warning.py', 'r', encoding='utf-8') as f:
    content = f.read()
# 找到并修复第357-365行左右的代码
old_code = """    if len(high_risk_provinces) > 0:
        st.success(f"✅ 共识别出 **{len(high_risk_provinces)}** 个高风险省份（红色标注）")
        
        # 显示高风险省份清单
        display_df = high_risk_provinces[['province', 'prediction', 'risk_label']].copy()
        display_df.columns = ['省份', f'{selected_indicator}预测值', '风险等级']
        display_df['风险等级'] = display_df['risk_label'].apply(
            lambda x: f"🔴 {x}" if x in ['高风险', '极高风险'] else f"🟡 {x}"
        )
        st.dataframe(display_df.style.map(
            lambda x: 'background-color: #ffcccc' if '🔴' in x else 'background-color: #fff3cd',
            subset=['风险等级']
        ), use_container_width=True)
    else:
        st.info("ℹ️ 当前所有省份风险等级均在可控范围内")"""
new_code = """    if len(high_risk_provinces) > 0:
        st.success(f"✅ 共识别出 **{len(high_risk_provinces)}** 个高风险省份（红色标注）")
        
        # 显示高风险省份清单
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
        st.info("ℹ️ 当前所有省份风险等级均在可控范围内")"""
if old_code in content:
    content = content.replace(old_code, new_code)
    with open('risk_warning.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ 已修复 risk_warning.py 中的 KeyError 问题！")
    print("   修复了 display_df['risk_label'] 的错误引用")
else:
    print("⚠️ 未找到完全匹配的代码块，尝试其他修复方式...")
    # 备用方案：直接注释掉有问题的部分
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if "display_df['风险等级'] = display_df['risk_label'].apply(" in line:
            # 找到这一行并修复
            lines[i] = line.replace("display_df['risk_label']", "display_df['风险等级']")
            print(f"   已修复第 {i+1} 行")
            break
    content = '\n'.join(lines)
    with open('risk_warning.py', 'w', encoding='utf-8') as f:
        f.write(content)
utils.set_state(success=True)
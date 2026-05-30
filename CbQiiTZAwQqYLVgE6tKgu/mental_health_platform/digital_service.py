"""
普惠心理服务（模拟）模块
功能：
- 在线心理健康测评（模拟）
- 生成个性化建议
"""
import streamlit as st
questions = [
    {
        'id': 1,
        'text': '最近两周你是否经常感到情绪低落、沮丧或绝望？',
        'options': [
            ('完全没有', 0),
            ('偶尔有', 1),
            ('经常有', 2),
            ('几乎每天', 3)
        ]
    },
    {
        'id': 2,
        'text': '最近两周你对以往喜欢的事情是否还保有兴趣？',
        'options': [
            ('和以前一样有兴趣', 0),
            ('兴趣减少', 1),
            ('兴趣明显减少', 2),
            ('几乎完全没兴趣', 3)
        ]
    },
    {
        'id': 3,
        'text': '你最近睡眠情况怎么样？',
        'options': [
            ('睡眠良好', 0),
            ('轻度失眠', 1),
            ('中度失眠', 2),
            ('严重失眠', 3)
        ]
    },
    {
        'id': 4,
        'text': '你最近是否感到容易疲劳或精力下降？',
        'options': [
            ('精力充沛', 0),
            ('轻度疲劳', 1),
            ('容易疲劳', 2),
            ('严重疲劳', 3)
        ]
    },
    {
        'id': 5,
        'text': '你对自己的评价是？',
        'options': [
            ('认为自己很有价值', 0),
            ('偶尔觉得自己没用', 1),
            ('经常觉得自己没用', 2),
            ('认为自己一无是处', 3)
        ]
    }
]
suggestions = {
    'low': """
✅ **测评结果：心理健康状况良好**
您当前得分较低，提示心理健康状态良好。
**建议：**
- 保持当前健康生活习惯
- 保持社交连接，定期与亲友交流
- 适度运动，保证规律作息
- 遇到压力及时调适，可以通过爱好缓解压力
""",
    'medium': """
⚠️ **测评结果：轻度情绪困扰，建议关注调适**
您当前存在轻度情绪相关症状，建议积极自我调适。
**建议：**
- 尝试规律运动，每天至少30分钟中等强度运动
- 学习深呼吸、正念冥想等放松技术
- 增加社交互动，多与信任的朋友倾诉交流
- 保证充足睡眠，避免熬夜和过度饮酒
- 如果两周后症状持续，可以寻求专业心理咨询帮助
""",
    'high': """
🔴 **测评结果：中度以上情绪症状，建议专业帮助**
您得分较高，提示存在比较明显的抑郁相关症状，建议尽快寻求专业帮助。
**建议：**
1. **立即行动**：联系当地精神卫生中心或正规医院精神科进行专业评估
2. **不要独处**：多和信任的家人朋友在一起，告知他们你的状态
3. **避免重大决策**：在情绪低落状态下尽量推迟重大人生决定
4. **专业帮助是有效手段**：专业心理咨询+必要时药物干预，大多数情况都会明显好转
> 💡 提示：寻求专业帮助不是软弱，就像感冒了看医生一样正常，请一定重视！
"""
}
def get_result_level(total_score):
    if total_score <= 5:
        return 'low', '良好', total_score
    elif total_score <= 10:
        return 'medium', '轻度困扰', total_score
    else:
        return 'high', '需要关注', total_score
def render_digital_service():
    st.subheader("🧠 普惠心理服务（模拟测评）")
    st.markdown("""
    > 💡 提示：本模块仅为演示数字化心理健康服务入口，测评结果仅供参考，不构成临床诊断。
    > 如有心理困扰，请及时联系专业精神卫生机构获得帮助。
    """)
    st.markdown("---")
    # 测评
    total_score = 0
    for q in questions:
        option_labels = [opt[0] for opt in q['options']]
        scores = [opt[1] for opt in q['options']]
        selected = st.radio(f"**Q{q['id']}: {q['text']}**", option_labels, index=0)
        score = scores[option_labels.index(selected)]
        total_score += score
    st.markdown("---")
    if st.button("📋 提交测评，查看结果"):
        level, level_name, score = get_result_level(total_score)
        st.markdown(f"### 📊 测评结果：{level_name} (总分 {score}/15)")
        if level == 'low':
            st.success(suggestions[level])
        elif level == 'medium':
            st.warning(suggestions[level])
        else:
            st.error(suggestions[level])
        st.markdown("---")
        st.info("""
        **重要提示**：
        本测评仅为群众性心理健康筛查科普性质，不能替代专业精神科医师诊断。
        如果您或您身边的人存在严重自杀想法，请立即联系：
        - 全国心理危机干预热线：400-161-9995
        - 当地精神卫生中心急诊
        """)
    else:
        st.info("请回答上面问题后，点击「提交测评」查看结果")
    st.markdown("---")
    st.subheader("🏥 全国心理援助热线信息")
    helper_data = [
        {'名称': '全国24小时心理危机干预热线', '电话': '400-161-9995 / 800-810-1117'},
        {'名称': '北京心理危机研究与干预中心', '电话': '010-82951332'},
        {'名称': '上海心理援助热线', '电话': '021-12320-5'},
        {'名称': '广州心理危机干预热线', '电话': '020-81899120'},
    ]
    for item in helper_data:
        st.markdown(f"- **{item['名称']}**: `{item['电话']}`")
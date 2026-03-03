import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

# --- 1. 页面配置与 UI 极致美化 ---
st.set_page_config(page_title="智护系统 - 极致易用演示版", layout="wide", initial_sidebar_state="expanded")

# 深度定制 CSS：将右侧按钮调整到“巨型”级别
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; border: 1px solid #eee; }

    /* 核心修改：将右侧 SOS 按钮尺寸最大化，并增加点击反馈感 */
    div[data-testid="column"]:nth-child(2) button[kind="primary"] {
        background-color: #ff3333 !important; /* 更醒目的红色 */
        color: white !important;
        height: 450px !important; /* 增加到 450px 高度，几乎撑满监控区 */
        width: 100% !important;
        font-size: 70px !important; /* 巨型字体 */
        font-weight: 900 !important;
        border-radius: 30px !important;
        box-shadow: 0px 15px 30px rgba(255, 51, 51, 0.5) !important;
        border: 4px solid white !important; /* 增加白边，模拟物理质感 */
        line-height: 1.2 !important;
        white-space: pre-wrap !important;
        transition: transform 0.1s, box-shadow 0.1s !important;
    }

    /* 模拟按钮按下时的微小缩放效果 */
    div[data-testid="column"]:nth-child(2) button[kind="primary"]:active {
        transform: scale(0.98);
        box-shadow: 0px 5px 10px rgba(255, 51, 51, 0.4) !important;
    }

    .stChatMessage { border-left: 5px solid #2E86C1; background-color: #f0f7ff; }
    .report-card { padding: 15px; border-radius: 10px; border: 1px solid #ddd; background: white; }
    </style>
    """, unsafe_allow_html=True)


# --- 2. 严谨的行为数据模拟逻辑 ---
def get_behavior_data(mode):
    base = np.random.normal(0.5, 0.1, 24)
    if mode == "疑似跌倒":
        base[18] = 4.8
    elif mode == "静默异常":
        base[12:22] = 0.05
    return base


# --- 3. 侧边栏：管理后台 ---
with st.sidebar:
    st.title("🛡️ 智护后台控制")
    st.subheader("设备自检系统")
    battery = st.slider("老人手机电量 (%)", 0, 100, 85)
    network = st.toggle("网络连接状态", value=True)
    if battery < 20: st.error("⚠️ 提醒：老人手机电量低")
    if not network: st.warning("⚠️ 警告：设备已离线")

    st.divider()
    scenario = st.selectbox("核心场景模拟", ["正常守护中", "疑似跌倒", "静默异常"])
    st.info("原理：利用内置陀螺仪实现 24h 守护。")

# --- 4. 主界面：核心监控与响应层 ---
st.title("“智护”——基于手机行为特征分析的安全守护系统")
st.caption("隐私脱敏 | AI 异常检测 | 超大按钮交互 | 黄金救援")

# 4.1 顶部数据看板
m1, m2, m3, m4 = st.columns(4)
m1.metric("今日累计活跃", "6.5 小时", "正常")
m2.metric("作息规律度", "94%", "+2%")
m3.metric("当前状态", "在线" if network else "离线")
m4.metric("守护等级", "黄金守护")

st.divider()

# 4.2 核心展示：行为建模图表(左) + 巨型 SOS 按钮(右)
col_graph, col_sos = st.columns([1.8, 1.2])  # 稍微调宽了按钮列的占比

with col_graph:
    st.subheader("📊 24小时行为特征分析")
    chart_data = get_behavior_data(scenario)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[f"{i}:00" for i in range(24)], y=chart_data,
        mode='lines+markers', name='活跃指数',
        line=dict(color='#2E86C1', width=3), fill='tozeroy'
    ))
    fig.update_layout(height=450, margin=dict(l=10, r=10, t=10, b=10), hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

with col_sos:
    st.subheader("🆘 紧急求助 (超大尺寸)")
    # 文字增加了空格确保视觉居中
    if st.button("🚨\nSOS\n救助", type="primary"):
        st.toast("🚨 警报已实时发送至所有联系人！", icon="🆘")
        st.error("**[系统最高级响应]**\n\n已跳过核实环节，正在呼叫紧急联系人并共享实时位置数据。")

# --- 5. 底部功能层：分级处置与深度分析 (保持所有原有功能) ---
st.divider()
col_bottom_l, col_bottom_r = st.columns([1, 1])

# 5.1 底部左侧：分级递进通知逻辑
with col_bottom_l:
    st.subheader("🔔 异常响应逻辑演示")
    if scenario == "正常守护中":
        st.success("✅ 目前行为轨迹平稳，符合老人常态作息。")
    else:
        st.error(f"🚨 识别异常：{scenario}")
        with st.status("执行分级处置程序...", expanded=True):
            st.write("1. 推送优先级提醒至子女 App (确认环境安全)")
            st.write("2. 发起 AI 语音核实通话 (区分误触与意外)")

        st.write("---")
        st.write("**AI 语音日志：**")
        if st.button("查看最新核实对话"):
            with st.chat_message("assistant"):
                st.write("**AI:** 您好，检测到异常震动，请问您安全吗？")
                st.write("**老人回复:** '我手机不小心摔了，我人挺好的，别担心。'")
                st.success("✅ 确认误报：系统已自动闭环，未干扰急救资源。")

# 5.2 底部右侧：作息规律分析与 AI 报告
with col_bottom_r:
    st.subheader("📅 作息建模分析")
    routine_df = pd.DataFrame({
        "核心指标": ["起床预测", "用药时间", "午休特征", "预计入睡"],
        "基准参考点": ["07:30", "09:00", "13:00", "22:00"],
        "今日实测": ["+10min", "已标记", "正常", "监测中"]
    })
    st.table(routine_df)

    if st.button("🚀 生成本周 AI 健康守护报告"):
        st.markdown('<div class="report-card">', unsafe_allow_html=True)
        st.markdown("""
        **📝 智护周报（数据已脱敏）**
        * **稳定性分析**：本周行为模型规律度 92%，整体健康状况良好。
        * **静默预警**：未检测到长于 4 小时的异常静默。
        * **💡 专家提示**：周三起夜行为分析异常，建议检查室内夜灯亮度以防绊倒。
        """)
        st.markdown('</div>', unsafe_allow_html=True)
        st.download_button("导出 PDF", data="SAMPLE", file_name="weekly_report.pdf")
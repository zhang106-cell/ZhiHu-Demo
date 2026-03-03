import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit.components.v1 as components
import time

# --- 1. 页面配置 ---
st.set_page_config(page_title="智护系统 - 全环境适配版", layout="wide", initial_sidebar_state="expanded")

# 初始化状态
if 'sos_active' not in st.session_state: st.session_state.sos_active = False
if 'cancel_clicked' not in st.session_state: st.session_state.cancel_clicked = False

# --- 核心修改：适配夜间模式的 CSS ---
st.markdown("""
    <style>
    /* 基础背景适配 */
    .main { background-color: transparent; }
    
    /* 适配指标卡片：在深色模式下使用半透明深色，浅色模式使用白色 */
    .stMetric { 
        background-color: rgba(255, 255, 255, 0.8); 
        padding: 15px; border-radius: 10px; border: 1px solid #eee; 
    }
    
    /* 报告卡片适配夜间模式 */
    .report-card { 
        padding: 20px; border-radius: 12px; border: 1px solid #d1d9e6; 
        background: #ffffff; color: #333; 
    }

    /* 夜间模式媒体查询：当手机开启黑夜模式时执行 */
    @media (prefers-color-scheme: dark) {
        .stMetric { 
            background-color: rgba(40, 40, 40, 0.9) !important; 
            border: 1px solid #444 !important; 
            color: white !important;
        }
        .report-card { 
            background: #262730 !important; 
            color: #ececec !important; 
            border: 1px solid #444 !important;
        }
        h1, h2, h3, p, span { color: #ffffff !important; }
    }

    iframe { height: 500px !important; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. 模拟数据逻辑 ---
def get_behavior_data(mode):
    base = np.random.normal(0.5, 0.1, 24)
    if mode == "疑似跌倒": base[18] = 4.8
    elif mode == "静默异常": base[12:22] = 0.05
    return base

# --- 3. 侧边栏 ---
with st.sidebar:
    st.title("🛡️ 智护后台控制")
    battery = st.slider("老人手机电量 (%)", 0, 100, 85)
    network = st.toggle("网络连接状态", value=True)
    st.divider()
    scenario = st.selectbox("核心场景模拟", ["正常守护中", "疑似跌倒", "静默异常"])

# --- 4. 主界面：监控看板 ---
st.title("“智护”——安全守护系统")
st.caption("隐私脱敏 | AI 异常检测 | 长按防误触 | 黄金救援")

m1, m2, m3, m4 = st.columns(4)
m1.metric("今日活跃", "6.5h", "正常")
m2.metric("作息规律", "94%", "+2%")
m3.metric("最后活跃", "1min前")
m4.metric("守护等级", "黄金")

st.divider()

col_graph, col_sos = st.columns([1, 1])

with col_graph:
    st.subheader("📊 行为特征分析")
    chart_data = get_behavior_data(scenario)
    fig = go.Figure(go.Scatter(x=[f"{i}:00" for i in range(24)], y=chart_data, mode='lines+markers', line=dict(color='#2E86C1', width=3), fill='tozeroy'))
    
    # 图表主题适配：自动跟随系统
    fig.update_layout(
        height=500, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color="gray") # 保证坐标轴在黑白背景下均可见
    )
    st.plotly_chart(fig, use_container_width=True)

with col_sos:
    st.subheader("🆘 紧急求助 (长按 3 秒)")
    
    # SOS 按钮本身是高对比红色，夜间模式依然最醒目
    sos_js = """
    <div id="sos-box" style="text-align: center;"><button id="sos-btn" style="background: #ff3333; color: white; width: 100%; height: 450px; font-size: 80px; font-weight: bold; border-radius: 40px; border: 10px solid #fff; box-shadow: 0 15px 30px rgba(255,51,51,0.4); cursor: pointer; outline: none;">按住 3 秒<br>SOS</button><div id="msg" style="margin-top: 15px; font-size: 24px; color: #ff3333; font-weight: bold;">等待操作</div></div>
    <script>
        let timer, shakeTimer;
        const btn = document.getElementById('sos-btn');
        const msg = document.getElementById('msg');
        function start() {
            btn.style.transform = "scale(0.98)";
            msg.innerText = "正在识别按压...";
            shakeTimer = setTimeout(() => { if(window.navigator.vibrate) window.navigator.vibrate(200); msg.innerText = "继续按住，即将报警..."; }, 1500);
            timer = setTimeout(() => { if(window.navigator.vibrate) window.navigator.vibrate([300, 100, 300]); btn.innerText = "触发成功"; msg.innerText = "⚠️ 自动进入倒计时..."; window.parent.postMessage({type: 'sos_triggered'}, '*'); }, 3000);
        }
        function end() { btn.style.transform = "scale(1)"; clearTimeout(timer); clearTimeout(shakeTimer); if(btn.innerText !== "触发成功") msg.innerText = "已重置"; }
        btn.addEventListener('mousedown', start); btn.addEventListener('mouseup', end);
        btn.addEventListener('touchstart', (e) => { e.preventDefault(); start(); }); btn.addEventListener('touchend', end);
    </script>
    """
    components.html(sos_js, height=520)

    trigger = st.checkbox("📡 模拟接收信号", value=st.session_state.sos_active)
    if trigger:
        st.session_state.sos_active = True
        status_box = st.empty()
        btn_box = st.empty()
        for i in range(5, 0, -1):
            if st.session_state.cancel_clicked: break
            status_box.error(f"🚨 SOS 已触发！倒计时 {i} 秒...")
            if btn_box.button("🔴 取消报警", key=f"c_{i}"):
                st.session_state.cancel_clicked = True
                break
            time.sleep(1)
        
        if st.session_state.cancel_clicked:
            status_box.success("✅ 报警已取消。")
            btn_box.empty()
            st.session_state.sos_active = False
            st.session_state.cancel_clicked = False
        else:
            status_box.warning("🆘 倒计时结束！")
            btn_box.empty()

# --- 5. 底部功能区 ---
st.divider()
cl, cr = st.columns(2)

with cl:
    st.subheader("🔔 响应闭环演示")
    if scenario == "正常守护中":
        st.success("✨ 系统运行良好。")
    else:
        st.error(f"🚨 监测到异常：{scenario}")
        with st.expander("分级处置详情", expanded=True):
            st.write("1. **推送提醒**：已通知子女。")
            st.write("2. **语音核实**：AI 正在通话...")
            st.info("**核实日志：**")
            with st.chat_message("assistant"): st.write("您安全吗？")
            with st.chat_message("user"): st.write("没事，手机掉了。")
            st.success("✅ 确认误报。")

with cr:
    st.subheader("📅 作息建模与 AI 报告")
    st.table(pd.DataFrame({"监测项": ["起床", "用药", "入睡"], "参考": ["07:30", "09:00", "22:00"], "今日": ["+10min", "已标记", "监测中"]}))
    
    if st.button("🚀 生成周报", use_container_width=True):
        with st.spinner("AI 建模中..."):
            time.sleep(1.5)
            st.markdown("""<div class="report-card">
                <h4>📝 周报摘要</h4>
                <ul><li>活跃度 0.88，规律度高。</li><li>提示：起夜异常，建议关注。</li></ul>
            </div>""", unsafe_allow_html=True)

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit.components.v1 as components
import time

# --- 1. 初始化与页面配置 ---
st.set_page_config(page_title="智护系统 - 工业级双端联动版", layout="wide")


# 将勾选逻辑独立为回调函数，避免页面渲染被强行中断
def mark_task_done(task_id):
    for t in st.session_state.todo_list:
        if t['id'] == task_id:
            t['done'] = True
            break


# 状态初始化（新增高频响应状态机）
if 'task_counter' not in st.session_state: st.session_state.task_counter = 10000
if 'todo_list' not in st.session_state:
    st.session_state.todo_list = [
        {"id": 1, "content": "💊 09:00 记得服药", "done": False},
        {"id": 2, "content": "🚶 10:30 楼下散步", "done": False}
    ]
if 'sos_status' not in st.session_state: st.session_state.sos_status = 'idle'  # idle, counting, alerted, cancelled
if 'sos_start_time' not in st.session_state: st.session_state.sos_start_time = 0
if 'last_scenario' not in st.session_state: st.session_state.last_scenario = None
if 'cached_chart_data' not in st.session_state: st.session_state.cached_chart_data = None

# --- 2. 界面样式 (保持原样) ---
st.markdown("""
    <style>
    .app-container { border: 3px solid #ddd; padding: 25px; border-radius: 40px; background: rgba(255,255,255,0.05); margin-bottom: 50px; position: relative; }
    .id-tag { background: #2E86C1; color: white; padding: 6px 25px; border-radius: 20px; font-weight: bold; margin-bottom: 20px; display: inline-block; font-size: 14px; }
    .elder-tag { background: #E67E22; }
    .task-done-text { text-decoration: line-through; color: #888 !important; opacity: 0.6; font-size: 20px; }
    .task-active-text { font-size: 20px; font-weight: 500; }
    .stMetric { background-color: rgba(255, 255, 255, 0.8); padding: 15px; border-radius: 15px; border: 1px solid #eee; }
    @media (prefers-color-scheme: dark) {
        .stMetric { background-color: rgba(40, 40, 40, 0.9) !important; color: white !important; border: 1px solid #444 !important; }
        .app-container { border-color: #444; }
    }
    [data-testid="stForm"] { border: none; padding: 0; }
    </style>
    """, unsafe_allow_html=True)

# --- 3. 侧边栏 ---
with st.sidebar:
    st.header("⚙️ 开发者控制台")
    scenario = st.selectbox("核心场景模拟", ["正常守护中", "疑似跌倒", "静默异常"])
    battery = st.slider("老人手机电量 (%)", 0, 100, 85)

if scenario != st.session_state.last_scenario:
    base_data = np.random.normal(0.5, 0.1, 24)
    if scenario == "疑似跌倒":
        base_data[18] = 4.8
    elif scenario == "静默异常":
        base_data[12:22] = 0.05
    st.session_state.cached_chart_data = base_data
    st.session_state.last_scenario = scenario

# =================================================================
# 【上页面：亲属监控端】
# =================================================================
st.markdown('<div class="app-container">', unsafe_allow_html=True)
st.markdown('<span class="id-tag">📱 亲属监控端 (子女/护理人员)</span>', unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)
m1.metric("今日活跃", "6.5h", "正常")
m2.metric("作息规律", "94%", "+2%")
m3.metric("最后活跃", "1min前")
m4.metric("手机电量", f"{battery}%")

st.divider()
col_rel_left, col_rel_right = st.columns([1.2, 0.8])

with col_rel_left:
    st.subheader("📊 24h 行为特征分析")
    fig = go.Figure(go.Scatter(x=[f"{i}:00" for i in range(24)], y=st.session_state.cached_chart_data, fill='tozeroy',
                               line=dict(color='#2E86C1')))
    fig.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)

with col_rel_right:
    st.subheader("📋 待办实时看板")

    with st.form("rel_form_v5", clear_on_submit=True):
        rel_in = st.text_input("➕ 远程新增提醒", placeholder="输入并回车...")
        if st.form_submit_button("发送"):
            if rel_in.strip():
                st.session_state.task_counter += 1
                st.session_state.todo_list.append(
                    {"id": st.session_state.task_counter, "content": f"📢 子女提醒：{rel_in}", "done": False})
                st.rerun()

    for task in st.session_state.todo_list:
        icon = "✅" if task['done'] else "⏳"
        st.write(f"{icon} {task['content']}")

st.divider()
cl1, cl2 = st.columns(2)
with cl1:
    st.subheader("🔔 响应闭环演示")
    if scenario != "正常守护中":
        st.error(f"🚨 监测到异常：{scenario}")
        with st.expander("查看 AI 核实日志", expanded=True):
            st.write("1. 推送一级预警通知")
            with st.chat_message("assistant"): st.write("您好，请问您安全吗？")
            with st.chat_message("user"): st.write("(语音回传): '没事。'")
    else:
        st.success("✨ 系统运行良好。")

with cl2:
    st.subheader("📅 AI 健康报告")
    if st.button("🚀 生成周报", use_container_width=True, key="btn_report_v5"):
        time.sleep(0.5);
        st.info("周报：正常。")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<div style='text-align:center; padding: 10px;'><h2 style='color:#888;'>⬇️ 老人生活端页面 ⬇️</h2></div>",
            unsafe_allow_html=True)

# =================================================================
# 【下页面：老人生活端】
# =================================================================
st.markdown('<div class="app-container">', unsafe_allow_html=True)
st.markdown('<span class="id-tag elder-tag">👴 老人生活端 (极简版)</span>', unsafe_allow_html=True)

col_e_left, col_e_right = st.columns([1, 1])

with col_e_left:
    st.subheader("📅 今日记事提醒")

    with st.container():
        for t in st.session_state.todo_list:
            c1, c2 = st.columns([0.85, 0.15])
            with c1:
                style = "task-done-text" if t['done'] else "task-active-text"
                st.markdown(f"<p class='{style}'>{t['content']}</p>", unsafe_allow_html=True)
            with c2:
                st.checkbox("", key=f"c_v5_{t['id']}", value=t['done'], disabled=t['done'], on_change=mark_task_done,
                            args=(t['id'],))

    st.divider()
    st.write("**✍️ 自己记点事：**")

    with st.form("e_form_v5_1", clear_on_submit=True):
        e_in_1 = st.text_input("记事本 1", placeholder="点击输入...")
        if st.form_submit_button("保存"):
            if e_in_1.strip():
                st.session_state.task_counter += 1
                st.session_state.todo_list.append(
                    {"id": st.session_state.task_counter, "content": f"📝 老人自记：{e_in_1}", "done": False})
                st.rerun()

    with st.form("e_form_v5_2", clear_on_submit=True):
        e_in_2 = st.text_input("记事本 2", placeholder="点击输入...")
        if st.form_submit_button("保存"):
            if e_in_2.strip():
                st.session_state.task_counter += 1
                st.session_state.todo_list.append(
                    {"id": st.session_state.task_counter, "content": f"📝 老人自记：{e_in_2}", "done": False})
                st.rerun()

with col_e_right:
    st.subheader("🆘 紧急求助 (长按 3 秒)")
    # 【修复重点 1】：JS跨域自动触发联动开关
    sos_js = """
    <div style="text-align: center;"><button id="sos-btn" style="background: #ff3333; color: white; width: 100%; height: 420px; font-size: 80px; font-weight: bold; border-radius: 40px; border: 10px solid #fff; box-shadow: 0 15px 30px rgba(255,51,51,0.4); cursor: pointer; outline: none;">按住<br>SOS</button></div>
    <script>
        let t; const btn = document.getElementById('sos-btn');
        function start() { 
            t = setTimeout(() => { 
                btn.innerHTML = "已触发"; 
                // 搜索父级框架并自动点击我们预设的触发开关
                const pTags = window.parent.document.querySelectorAll("p");
                for (let p of pTags) {
                    if (p.innerText.includes("模拟触发报警")) { p.click(); break; }
                }
                setTimeout(() => { btn.innerHTML = "按住<br>SOS"; }, 6000); // 结束后重置样式
            }, 3000); 
        }
        function end() { clearTimeout(t); if(btn.innerText !== "已触发") btn.innerHTML = "按住<br>SOS"; }
        btn.addEventListener('mousedown', start); btn.addEventListener('mouseup', end);
        btn.addEventListener('touchstart', (e) => { e.preventDefault(); start(); }); btn.addEventListener('touchend', end);
    </script>
    """
    components.html(sos_js, height=480)


    # 隐藏的回调开关：用于衔接JS与Python的高频状态机
    def trigger_toggled():
        if st.session_state.sos_check_v5:
            st.session_state.sos_status = 'counting'
            st.session_state.sos_start_time = time.time()
        else:
            st.session_state.sos_status = 'idle'


    st.checkbox("📡 演示：模拟触发报警", key="sos_check_v5", on_change=trigger_toggled)

    # 【修复重点 2】：高频状态轮询，取消响应快如闪电
    m_a = st.empty()
    b_a = st.empty()

    if st.session_state.sos_status == 'counting':
        elapsed = time.time() - st.session_state.sos_start_time
        remaining = 5 - int(elapsed)

        if remaining > 0:
            m_a.error(f"🚨 SOS 已触发！{remaining} 秒后将正式报警...")
            if b_a.button("🔴 取消报警", key="cancel_v5"):
                st.session_state.sos_status = 'cancelled'
                st.session_state.sos_check_v5 = False  # 重置开关
                st.rerun()
            time.sleep(0.2)  # 高频0.2秒轮询，取代之前的阻塞1秒
            st.rerun()
        else:
            st.session_state.sos_status = 'alerted'
            st.rerun()

    elif st.session_state.sos_status == 'alerted':
        m_a.warning("🆘 救援已启动")
    elif st.session_state.sos_status == 'cancelled':
        m_a.success("✅ 已撤回")

st.markdown('</div>', unsafe_allow_html=True)

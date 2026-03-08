import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit.components.v1 as components
import time
from datetime import datetime, timedelta

# --- 1. 初始化与页面配置 ---
st.set_page_config(page_title="智护系统", layout="wide")


# 回调函数：任务完成
def mark_task_done(task_id):
    for t in st.session_state.todo_list:
        if t['id'] == task_id:
            t['done'] = True
            break


# 回调函数：删除已完成任务 (自动向前填补)
def delete_task(task_id):
    st.session_state.todo_list = [t for t in st.session_state.todo_list if t['id'] != task_id]


# 回调函数：安全重置状态，避免组件实例化后强行修改引发报错
def cancel_sos():
    st.session_state.sos_status = 'cancelled'
    st.session_state.sos_check_v10 = False


def trigger_toggled():
    if st.session_state.sos_check_v10:
        st.session_state.sos_status = 'counting'
        st.session_state.sos_start_time = time.time()
    else:
        st.session_state.sos_status = 'idle'


# 状态初始化
if 'task_counter' not in st.session_state: st.session_state.task_counter = 10000
if 'todo_list' not in st.session_state:
    st.session_state.todo_list = [
        {"id": 1, "content": "09:00 记得服药", "done": False},
        {"id": 2, "content": "10:30 楼下散步", "done": False}
    ]
if 'sos_status' not in st.session_state: st.session_state.sos_status = 'idle'
if 'sos_start_time' not in st.session_state: st.session_state.sos_start_time = 0
if 'last_scenario' not in st.session_state: st.session_state.last_scenario = None
if 'cached_chart_data' not in st.session_state: st.session_state.cached_chart_data = None
if 'sos_check_v10' not in st.session_state: st.session_state.sos_check_v10 = False

# 新增：AI 交互日志数据初始化 (按日期存储)
if 'ai_logs' not in st.session_state:
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    st.session_state.ai_logs = {
        today: [
            {"time": "14:20", "speaker": "AI", "text": "察觉到您在沙发上休息时间较长，请问您一切都好吗？"},
            {"time": "14:21", "speaker": "老人", "text": "我没事，在看电视呢。"},
            {"time": "14:21", "speaker": "AI", "text": "好的，祝您观影愉快。如有需要随时唤醒我。"}
        ],
        yesterday: [
            {"time": "08:15", "speaker": "老人", "text": "小护小护，帮我加上下午三点测血压。"},
            {"time": "08:15", "speaker": "AI", "text": "已为您添加待办：15:00 测量血压。"}
        ]
    }

# --- 2. 界面样式 (高级简约风 + AI模块专属样式) ---
st.markdown("""
    <style>
    /* 侧边栏艺术字 Logo */
    .brand-logo { text-align: center; margin: 10px 0 50px 0; }
    .brand-title { font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif; font-size: 56px; font-weight: 800; color: #111; letter-spacing: 16px; margin-left: 16px; line-height: 1.1; }
    .brand-subtitle { font-family: "SF Pro Display", -apple-system, sans-serif; font-size: 11px; color: #888; letter-spacing: 5px; text-transform: uppercase; margin-top: 4px; }

    /* 主容器 */
    .app-container { padding: 35px 30px; border-radius: 24px; background: #ffffff; margin-bottom: 40px; box-shadow: 0 8px 30px rgba(0,0,0,0.03); border: 1px solid #f1f1f1; }

    /* 标签组 */
    .id-tag { background: #f0f4f8; color: #334155; padding: 6px 18px; border-radius: 30px; font-weight: 600; margin-bottom: 24px; display: inline-block; font-size: 14px; letter-spacing: 0.5px; }
    .elder-tag { background: #fff7ed; color: #c2410c; }

    /* 任务样式与按键 */
    .task-done-text { text-decoration: line-through; color: #a1a1aa !important; font-size: 18px; }
    .task-active-text { font-size: 18px; font-weight: 500; color: #1e293b; }
    button[kind="secondary"] { border-radius: 8px !important; }

    /* 指标与报告框 */
    .stMetric { background-color: #f8fafc; padding: 15px 20px; border-radius: 16px; border: 1px solid #f1f5f9; }
    .ai-report-box { background: #f8fafc; padding: 25px; border-radius: 16px; border: 1px solid #e2e8f0; margin-top: 15px; }
    .ai-report-title { margin-top: 0; color: #0f172a; font-size: 18px; font-weight: 600; margin-bottom: 8px;}
    .ai-report-meta { color: #64748b; font-size: 13px; margin-bottom: 20px; border-bottom: 1px solid #e2e8f0; padding-bottom: 12px;}
    .ai-report-list { color: #334155; font-size: 14px; line-height: 1.8; padding-left: 20px; margin-bottom: 0;}

    /* AI 交互日志样式 (亲属端) */
    .log-date-header { font-size: 14px; font-weight: 600; color: #64748b; margin: 15px 0 10px 0; border-bottom: 1px solid #e2e8f0; padding-bottom: 5px; }
    .log-row { display: flex; margin-bottom: 10px; font-size: 14.5px; line-height: 1.5;}
    .log-time { width: 50px; color: #94a3b8; font-size: 13px; margin-top: 2px;}
    .log-speaker-ai { color: #0284c7; font-weight: 600; margin-right: 8px; width: 40px; text-align: right; }
    .log-speaker-user { color: #d97706; font-weight: 600; margin-right: 8px; width: 40px; text-align: right; }
    .log-text { color: #334155; flex: 1; }

    /* AI 智能波浪模块样式 (老人端) */
    @keyframes fluid-wave {
        0% { border-radius: 40% 60% 70% 30% / 40% 50% 60% 50%; transform: rotate(0deg); }
        100% { border-radius: 40% 60% 70% 30% / 40% 50% 60% 50%; transform: rotate(360deg); }
    }
    .ai-module-container { 
        display: flex; align-items: center; background: #f8fafc; 
        padding: 18px 20px; border-radius: 20px; border: 1px solid #e0f2fe; 
        margin-top: 25px; transition: all 0.3s ease;
    }
    .ai-wave-icon {
        width: 44px; height: 44px; min-width: 44px;
        background: linear-gradient(135deg, #bae6fd 0%, #3b82f6 100%);
        animation: fluid-wave 4s infinite linear;
        box-shadow: 0 0 18px rgba(59, 130, 246, 0.4);
        margin-right: 18px;
    }
    .ai-module-title { font-size: 16px; font-weight: 600; color: #0f172a; margin-bottom: 2px; }
    .ai-module-desc { font-size: 13px; color: #64748b; }

    /* 深色模式适配 */
    @media (prefers-color-scheme: dark) {
        .brand-title { color: #f8fafc; }
        .app-container { background: #1a1a1a; border: 1px solid #2d2d2d; box-shadow: 0 8px 30px rgba(0,0,0,0.2); }
        .id-tag { background: #2d3748; color: #e2e8f0; }
        .elder-tag { background: #4a3018; color: #fbd38d; }
        .stMetric { background-color: #252525 !important; border-color: #333 !important; }
        .task-active-text { color: #e2e8f0; }
        .ai-report-box, .ai-module-container { background: #252525; border-color: #333; }
        .ai-report-title, .ai-module-title { color: #f8fafc; }
        .ai-report-meta, .ai-module-desc, .log-date-header { color: #94a3b8; border-color: #333; }
        .ai-report-list, .log-text { color: #cbd5e1; }
        .ai-wave-icon { box-shadow: 0 0 20px rgba(59, 130, 246, 0.2); }
    }

    [data-testid="stForm"] { border: none; padding: 0; }
    .st-emotion-cache-1ebyn3l { display: none; }
    </style>
    """, unsafe_allow_html=True)

# --- 3. 侧边栏 ---
with st.sidebar:
    st.markdown("""
        <div class="brand-logo">
            <div class="brand-title">智护</div>
            <div class="brand-subtitle">Smart Care System</div>
        </div>
    """, unsafe_allow_html=True)
    st.header("开发者控制台")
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
st.markdown('<span class="id-tag">亲属监控端 (子女/护理人员)</span>', unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)
m1.metric("今日活跃", "6.5 h", "正常")
m2.metric("作息规律", "94%", "+2%")
m3.metric("最后活跃", "1 min 前")
m4.metric("手机电量", f"{battery}%")

st.divider()
col_rel_left, col_rel_right = st.columns([1.2, 0.8])

with col_rel_left:
    st.subheader("24h 行为特征分析")
    fig = go.Figure(go.Scatter(x=[f"{i}:00" for i in range(24)], y=st.session_state.cached_chart_data, fill='tozeroy',
                               line=dict(color='#3b82f6')))
    fig.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)

with col_rel_right:
    st.subheader("待办实时看板")
    with st.form("rel_form_v10", clear_on_submit=True):
        rel_in = st.text_input("远程新增提醒", placeholder="输入并回车...")
        if st.form_submit_button("发送"):
            if rel_in.strip():
                st.session_state.task_counter += 1
                st.session_state.todo_list.append(
                    {"id": st.session_state.task_counter, "content": f"子女提醒：{rel_in}", "done": False})
                st.rerun()

    for task in st.session_state.todo_list:
        rc1, rc2 = st.columns([0.85, 0.15])
        with rc1:
            icon = "✓" if task['done'] else "○"
            color = "#a1a1aa" if task['done'] else "#334155"
            st.markdown(
                f"<div style='padding-top: 6px;'><span style='color:{color}; font-size:16px;'>{icon} {task['content']}</span></div>",
                unsafe_allow_html=True)
        with rc2:
            if task['done']:
                st.button("❌", key=f"del_rel_{task['id']}", on_click=delete_task, args=(task['id'],), help="删除记录")

st.divider()
cl1, cl2 = st.columns(2)
with cl1:
    st.subheader("响应闭环演示")
    if scenario != "正常守护中":
        st.error(f"监测到异常：{scenario}")
        with st.expander("查看核实日志", expanded=True):
            st.write("1. 推送一级预警通知")
            with st.chat_message("assistant"): st.write("您好，请问您安全吗？")
            with st.chat_message("user"): st.write("(语音回传): 没事。")
    else:
        st.success("系统运行良好")

with cl2:
    st.subheader("健康周报")
    if st.button("生成深度分析报告", use_container_width=True, key="btn_report_v10"):
        with st.spinner("AI 模型正在萃取多维健康特征..."):
            time.sleep(1.5)
        st.markdown("""
        <div class="ai-report-box">
            <div class="ai-report-title">AI 综合健康简报</div>
            <div class="ai-report-meta">分析周期：近 7 天 | 综合风险评级：<b>低风险 (A)</b></div>
            <ul class="ai-report-list">
                <li><b>行为特征：</b> 每日平均活动时长 6.2 小时，步态平稳度 94%，未见明显异常停留。</li>
                <li><b>作息睡眠：</b> 睡眠节律评分 91/100。夜间起夜平均 1.2 次，属正常生理范围。</li>
                <li><b>任务依从：</b> 用药及日常提醒完成率 100%，自我管理意识良好。</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# 新增：亲属端的 AI 语音交互日志模块
st.markdown("<br>", unsafe_allow_html=True)
with st.expander("💬 查阅 AI 语音管家交互日志", expanded=False):
    for date_key, logs in st.session_state.ai_logs.items():
        st.markdown(f"<div class='log-date-header'>{date_key}</div>", unsafe_allow_html=True)
        for log in logs:
            speaker_class = "log-speaker-ai" if log['speaker'] == "AI" else "log-speaker-user"
            st.markdown(f"""
            <div class='log-row'>
                <div class='log-time'>{log['time']}</div>
                <div class='{speaker_class}'>{log['speaker']}</div>
                <div class='log-text'>{log['text']}</div>
            </div>
            """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

st.markdown(
    "<div style='text-align:center; padding: 20px 0;'><p style='color:#cbd5e1; font-size:14px; letter-spacing: 2px;'>— 物理设备界线 —</p></div>",
    unsafe_allow_html=True)

# =================================================================
# 【下页面：老人生活端】
# =================================================================
st.markdown('<div class="app-container">', unsafe_allow_html=True)
st.markdown('<span class="id-tag elder-tag">老人生活端 (极简模式)</span>', unsafe_allow_html=True)

col_e_left, col_e_right = st.columns([1, 1])

with col_e_left:
    st.subheader("今日记事提醒")
    with st.container():
        for t in st.session_state.todo_list:
            c1, c2, c3 = st.columns([0.75, 0.12, 0.13])
            with c1:
                style = "task-done-text" if t['done'] else "task-active-text"
                st.markdown(f"<p class='{style}' style='margin-top: 6px;'>{t['content']}</p>", unsafe_allow_html=True)
            with c2:
                st.checkbox("", key=f"c_v10_{t['id']}", value=t['done'], disabled=t['done'], on_change=mark_task_done,
                            args=(t['id'],))
            with c3:
                if t['done']:
                    st.button("❌", key=f"del_eld_{t['id']}", on_click=delete_task, args=(t['id'],), help="删除记录")

    st.divider()
    st.write("自己记点事：")
    with st.form("e_form_v10_1", clear_on_submit=True):
        e_in_1 = st.text_input("记事本 1", placeholder="点击输入...", label_visibility="collapsed")
        if st.form_submit_button("保存"):
            if e_in_1.strip():
                st.session_state.task_counter += 1
                st.session_state.todo_list.append(
                    {"id": st.session_state.task_counter, "content": f"个人记录：{e_in_1}", "done": False})
                st.rerun()

    # 新增：老人端的 AI 语音唤醒模块
    st.markdown("""
        <div class="ai-module-container">
            <div class="ai-wave-icon"></div>
            <div>
                <div class="ai-module-title">AI 管家随时待命</div>
                <div class="ai-module-desc">唤醒词 <b>"小护小护"</b> / 自动检测跌倒询问</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

with col_e_right:
    st.subheader("紧急求助 (长按)")

    sos_js = """
    <div style="text-align: center;">
        <button id="sos-btn" style="
            background: linear-gradient(145deg, #ef4444, #dc2626);
            color: white;
            width: 100%;
            height: 420px;
            font-size: 64px;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            font-weight: 500;
            letter-spacing: 2px;
            border-radius: 36px;
            border: none;
            box-shadow: 0 15px 35px rgba(239, 68, 68, 0.25);
            cursor: pointer;
            outline: none;
            transition: all 0.2s ease;
        ">SOS</button>
    </div>
    <script>
        let t; const btn = document.getElementById('sos-btn');
        function start() { 
            btn.style.transform = 'scale(0.97)';
            btn.style.boxShadow = '0 5px 15px rgba(239, 68, 68, 0.4)';
            t = setTimeout(() => { 
                btn.innerHTML = "已触发"; 
                const pTags = window.parent.document.querySelectorAll("p");
                for (let p of pTags) {
                    if (p.innerText.includes("演示：模拟触发报警")) { p.click(); break; }
                }
                setTimeout(() => { btn.innerHTML = "SOS"; }, 6000);
            }, 3000); 
        }
        function end() { 
            clearTimeout(t); 
            btn.style.transform = 'scale(1)';
            btn.style.boxShadow = '0 15px 35px rgba(239, 68, 68, 0.25)';
            if(btn.innerText !== "已触发") btn.innerHTML = "SOS"; 
        }
        btn.addEventListener('mousedown', start); btn.addEventListener('mouseup', end);
        btn.addEventListener('touchstart', (e) => { e.preventDefault(); start(); }); btn.addEventListener('touchend', end);
    </script>
    """
    components.html(sos_js, height=480)

    st.checkbox("演示：模拟触发报警", key="sos_check_v10", on_change=trigger_toggled)

    m_a = st.empty()
    b_a = st.empty()

    if st.session_state.sos_status == 'counting':
        elapsed = time.time() - st.session_state.sos_start_time
        remaining = 5 - int(elapsed)

        if remaining > 0:
            m_a.error(f"SOS 已触发！{remaining} 秒后将正式报警...")
            b_a.button("取消报警", key="btn_cancel_v10", on_click=cancel_sos)

            time.sleep(0.1)
            if st.session_state.sos_status == 'counting':
                st.rerun()
        else:
            st.session_state.sos_status = 'alerted'
            st.rerun()

    elif st.session_state.sos_status == 'alerted':
        m_a.warning("救援已启动")
    elif st.session_state.sos_status == 'cancelled':
        m_a.success("报警已撤回")

st.markdown('</div>', unsafe_allow_html=True)

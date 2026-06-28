import streamlit as st
import httpx
import os
from datetime import date, datetime
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="TaskFlow", page_icon="\u2728", layout="wide", initial_sidebar_state="expanded")

st.markdown(""""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
#MainMenu, footer, header[data-testid="stHeader"] {display: none !important;}
div[data-testid="stToolbar"] {display: none !important;}
div[data-testid="stDecoration"] {display: none !important;}
.stApp { background: #F8FAFC !important; font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important; border-right: 1px solid rgba(148,163,184,0.08); }
section[data-testid="stSidebar"] * { color: #FFFFFF !important; }
section[data-testid="stSidebar"] [data-testid="stMarkdownLabel"] { color: #94A3B8 !important; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.1) !important; }
section[data-testid="stSidebar"] .stRadio > div { gap: 2px !important; }
section[data-testid="stSidebar"] .stRadio > div > label {
    padding: 8px 14px !important; border-radius: 8px !important;
    margin: 0 !important; min-height: 0 !important;
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div { gap: 0.25rem !important; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] { margin: 0 !important; }
.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 20px 0; }
.kpi-card {
    background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px;
    padding: 22px 20px; position: relative; overflow: hidden; transition: transform 0.2s, box-shadow 0.2s;
}
.kpi-card:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(0,0,0,0.08); }
.kpi-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px; }
.kpi-card.blue::before { background: linear-gradient(90deg, #3B82F6, #8B5CF6); }
.kpi-card.green::before { background: linear-gradient(90deg, #22C55E, #06B6D4); }
.kpi-card.amber::before { background: linear-gradient(90deg, #F59E0B, #F97316); }
.kpi-card.red::before { background: linear-gradient(90deg, #EF4444, #F97316); }
.kpi-icon {
    width: 44px; height: 44px; border-radius: 10px; display: flex; align-items: center;
    justify-content: center; font-size: 20px; margin-bottom: 14px;
}
.kpi-card.blue .kpi-icon { background: rgba(59,130,246,0.1); }
.kpi-card.green .kpi-icon { background: rgba(34,197,94,0.1); }
.kpi-card.amber .kpi-icon { background: rgba(245,158,11,0.1); }
.kpi-card.red .kpi-icon { background: rgba(239,68,68,0.1); }
.kpi-value { font-size: 2rem; font-weight: 800; color: #0F172A; line-height: 1; margin-bottom: 4px; }
.kpi-label { font-size: 0.8rem; color: #94A3B8; font-weight: 500; }
.section-card { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; padding: 24px; margin-bottom: 20px; }
.section-card h3 { font-size: 1rem; font-weight: 700; color: #0F172A; margin-bottom: 16px; }
.progress-row { margin-bottom: 14px; }
.progress-row:last-child { margin-bottom: 0; }
.progress-label { display: flex; justify-content: space-between; margin-bottom: 6px; font-size: 0.85rem; }
.progress-label span:first-child { font-weight: 500; color: #0F172A; }
.progress-label span:last-child { color: #94A3B8; font-weight: 600; }
.progress-track { background: #F1F5F9; height: 10px; border-radius: 999px; overflow: hidden; }
.progress-fill { height: 100%; border-radius: 999px; transition: width 0.6s ease; }
.progress-fill.green { background: linear-gradient(90deg, #22C55E, #06B6D4); }
.progress-fill.amber { background: linear-gradient(90deg, #F59E0B, #F97316); }
.progress-fill.blue { background: linear-gradient(90deg, #3B82F6, #8B5CF6); }
.progress-fill.red { background: linear-gradient(90deg, #EF4444, #F97316); }
.badge { display: inline-flex; align-items: center; gap: 5px; padding: 4px 12px; border-radius: 999px; font-size: 0.75rem; font-weight: 600; white-space: nowrap; }
.badge-dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.badge-todo { background: rgba(59,130,246,0.1); color: #3B82F6; }
.badge-in_progress { background: rgba(245,158,11,0.1); color: #D97706; }
.badge-done { background: rgba(34,197,94,0.1); color: #16A34A; }
.badge-low { background: rgba(6,182,212,0.1); color: #0891B2; }
.badge-medium { background: rgba(245,158,11,0.1); color: #D97706; }
.badge-high { background: rgba(239,68,68,0.1); color: #DC2626; }
.task-table { width: 100%; border-collapse: collapse; }
.task-table thead th { padding: 12px 16px; font-size: 0.72rem; font-weight: 600; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em; text-align: left; border-bottom: 2px solid #E2E8F0; }
.task-table tbody td { padding: 14px 16px; font-size: 0.88rem; border-bottom: 1px solid #F1F5F9; }
.task-table tbody tr:hover { background: #F8FAFC; }
.task-table tbody tr:last-child td { border-bottom: none; }
.task-title { font-weight: 600; color: #0F172A; }
.task-id-tag { font-size: 0.72rem; color: #94A3B8; background: #F1F5F9; padding: 2px 7px; border-radius: 4px; margin-right: 8px; }
.overdue-item { display: flex; align-items: center; gap: 12px; padding: 14px 18px; background: rgba(239,68,68,0.04); border: 1px solid rgba(239,68,68,0.1); border-radius: 12px; margin-bottom: 8px; }
.overdue-item:last-child { margin-bottom: 0; }
.overdue-icon { width: 38px; height: 38px; background: rgba(239,68,68,0.1); border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 16px; }
.overdue-info { flex: 1; }
.overdue-info .title { font-weight: 600; color: #0F172A; font-size: 0.88rem; }
.overdue-info .date { font-size: 0.78rem; color: #EF4444; margin-top: 2px; }
.empty-state { text-align: center; padding: 60px 20px; color: #94A3B8; }
.empty-state .icon { font-size: 48px; margin-bottom: 12px; }
.empty-state h4 { font-weight: 600; color: #475569; margin-bottom: 6px; }
.form-card { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; padding: 32px; max-width: 700px; }
.stButton > button[kind="primary"], .stFormSubmitButton > button {
    background: linear-gradient(135deg, #3B82F6, #2563EB) !important; color: white !important;
    border: none !important; border-radius: 10px !important; font-weight: 600 !important;
    box-shadow: 0 2px 8px rgba(59,130,246,0.3) !important;
}
h1, h2, h3 { color: #0F172A !important; font-weight: 700 !important; }
hr { border-color: #E2E8F0; }
</style>
""", unsafe_allow_html=True)

def status_badge(status):
    labels = {"todo": "To Do", "in_progress": "In Progress", "done": "Done"}
    return f'<span class="badge badge-{status}"><span class="badge-dot"></span>{labels.get(status, status)}</span>'

def priority_badge(priority):
    icons = {"high": "&#9650;", "medium": "&#9654;", "low": "&#9660;"}
    return f'<span class="badge badge-{priority}">{icons.get(priority, "")} {priority.title()}</span>'

def fetch_api(method, endpoint, data=None, params=None):
    url = f"{API_BASE_URL}{endpoint}"
    try:
        with httpx.Client(timeout=10) as client:
            if method == "GET": response = client.get(url, params=params)
            elif method == "POST": response = client.post(url, json=data)
            elif method == "PUT": response = client.put(url, json=data)
            elif method == "DELETE": response = client.delete(url)
            response.raise_for_status()
            return response.json() if response.status_code != 204 else None
    except httpx.HTTPStatusError as e:
        st.error(f"API Error: {e.response.json().get('detail', 'Unknown error')}")
        return None
    except Exception as e:
        st.error(f"Connection Error: {e}")
        return None

# Sidebar
with st.sidebar:
    st.markdown(""""
    <div style="padding: 4px 0 8px 0;">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px;">
            <div style="width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,#3B82F6,#8B5CF6);
                        display:flex;align-items:center;justify-content:center;font-size:18px;color:white;font-weight:700;">T</div>
            <span style="font-size:1.3rem;font-weight:800;color:#F8FAFC;letter-spacing:-0.02em;">TaskFlow</span>
        </div>
        <p style="font-size:0.75rem;color:#64748B;margin:0;">Productivity. Simplified.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    page = st.radio("Navigate", ["Dashboard", "All Tasks", "New Task"], label_visibility="collapsed")
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<p style="font-size:0.7rem;color:#475569;text-align:center;margin:0;">v1.0.0 \u00b7 FastAPI + SQLite</p>', unsafe_allow_html=True)

# Dashboard
if page == "Dashboard":
    h1_col, h2_col = st.columns([5, 1])
    with h1_col:
        hour = datetime.now().hour
        greeting = "Good Morning" if hour < 12 else "Good Afternoon" if hour < 17 else "Good Evening"
        st.markdown(f"### {greeting}, User \U0001f44b")
        st.markdown('<p style="color:#64748B;margin-top:-8px;">Stay productive and manage your tasks efficiently.</p>', unsafe_allow_html=True)
    with h2_col:
        if st.button("\u21bb Refresh", use_container_width=True):
            st.rerun()

    stats = fetch_api("GET", "/tasks/stats")
    if stats:
        st.markdown(f"""
        <div class="kpi-grid">
            <div class="kpi-card blue"><div class="kpi-icon">\U0001f4cc</div><div class="kpi-value">{stats['total']}</div><div class="kpi-label">Total Tasks</div></div>
            <div class="kpi-card green"><div class="kpi-icon">\u2705</div><div class="kpi-value">{stats['done']}</div><div class="kpi-label">Completed</div></div>
            <div class="kpi-card amber"><div class="kpi-icon">\U0001f504</div><div class="kpi-value">{stats['in_progress']}</div><div class="kpi-label">In Progress</div></div>
            <div class="kpi-card red"><div class="kpi-icon">\u26a0\ufe0f</div><div class="kpi-value">{stats['overdue']}</div><div class="kpi-label">Overdue</div></div>
        </div>
        """, unsafe_allow_html=True)

        all_tasks_list = fetch_api("GET", "/tasks") or []
        total = max(stats["total"], 1)
        pct_done = (stats["done"] / total) * 100
        pct_prog = (stats["in_progress"] / total) * 100
        pct_todo = (stats["todo"] / total) * 100
        high_count = sum(1 for t in all_tasks_list if t.get("priority") == "high")
        med_count = sum(1 for t in all_tasks_list if t.get("priority") == "medium")
        low_count = sum(1 for t in all_tasks_list if t.get("priority") == "low")
        tot_t = max(1, len(all_tasks_list))
        today_str = date.today().isoformat()
        overdue = [t for t in all_tasks_list if t.get("due_date") and t["due_date"] < today_str and t["status"] != "done"]
        overdue_rows = ""
        for t in overdue:
            overdue_rows += f'<div class="overdue-item"><div class="overdue-icon">\u23f0</div><div class="overdue-info"><div class="title">{t["title"]}</div><div class="date">Due: {t["due_date"]}</div></div></div>'
        overdue_html = overdue_rows if overdue else '<p style="color:#22C55E;font-weight:500;padding:8px 0;">\u2713 No overdue tasks. You are on track!</p>'

        st.markdown(f"""
        <div class="section-card">
            <h3>\U0001f4c8 Task Progress</h3>
            <div class="progress-row"><div class="progress-label"><span>\u2705 Done</span><span>{pct_done:.1f}%</span></div><div class="progress-track"><div class="progress-fill green" style="width:{pct_done}%"></div></div></div>
            <div class="progress-row"><div class="progress-label"><span>\U0001f504 In Progress</span><span>{pct_prog:.1f}%</span></div><div class="progress-track"><div class="progress-fill amber" style="width:{pct_prog}%"></div></div></div>
            <div class="progress-row"><div class="progress-label"><span>\U0001f4dd To Do</span><span>{pct_todo:.1f}%</span></div><div class="progress-track"><div class="progress-fill blue" style="width:{pct_todo}%"></div></div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="section-card">
            <h3>\U0001f3af Priority Breakdown</h3>
            <div class="progress-row"><div class="progress-label"><span>\U0001f534 High</span><span>{high_count} task(s)</span></div><div class="progress-track"><div class="progress-fill red" style="width:{high_count/tot_t*100}%"></div></div></div>
            <div class="progress-row"><div class="progress-label"><span>\U0001f7e1 Medium</span><span>{med_count} task(s)</span></div><div class="progress-track"><div class="progress-fill amber" style="width:{med_count/tot_t*100}%"></div></div></div>
            <div class="progress-row"><div class="progress-label"><span>\U0001f7e2 Low</span><span>{low_count} task(s)</span></div><div class="progress-track"><div class="progress-fill green" style="width:{low_count/tot_t*100}%"></div></div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="section-card">
            <h3>\U0001f6a8 Overdue Tasks</h3>
            {overdue_html}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Could not load stats. Make sure the backend is running.")

# All Tasks
elif page == "All Tasks":
    st.markdown("### \U0001f4cb All Tasks")
    st.markdown('<p style="color:#64748B;margin-top:-8px;margin-bottom:16px;">View, filter, edit, and manage all your tasks.</p>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
    if 'search_val' not in st.session_state: st.session_state.search_val = ""
    if 'status_val' not in st.session_state: st.session_state.status_val = "All"
    if 'priority_val' not in st.session_state: st.session_state.priority_val = "All"
    with c1:
        st.text_input("Search", placeholder="\U0001f50d  Search tasks...", key="search_val", label_visibility="collapsed")
    with c2:
        st.selectbox("Status", ["All", "todo", "in_progress", "done"], key="status_val", format_func=lambda x: x.replace("_", " ").title() if x != "All" else "All Status")
    with c3:
        st.selectbox("Priority", ["All", "low", "medium", "high"], key="priority_val", format_func=lambda x: x.title() if x != "All" else "All Priority")
    with c4:
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        if st.button("\u2715 Clear", use_container_width=True):
            st.session_state.search_val = ""
            st.session_state.status_val = "All"
            st.session_state.priority_val = "All"
            st.rerun()
    params = {}
    if st.session_state.status_val != "All": params["status"] = st.session_state.status_val
    if st.session_state.priority_val != "All": params["priority"] = st.session_state.priority_val
    if st.session_state.search_val: params["search"] = st.session_state.search_val
    tasks = fetch_api("GET", "/tasks", params=params)
    if tasks is not None:
        st.markdown(f'<p style="color:#94A3B8;font-size:0.85rem;margin-bottom:12px;">Showing <strong style="color:#0F172A;">{len(tasks)}</strong> task(s)</p>', unsafe_allow_html=True)
        if not tasks:
            st.markdown('<div class="empty-state"><div class="icon">\U0001f4ed</div><h4>No tasks found</h4><p>Try adjusting your filters or create a new task.</p></div>', unsafe_allow_html=True)
        else:
            rows = ""
            for t in tasks:
                due = t.get("due_date") or "\u2014"
                rows += f"<tr><td><span class='task-id-tag'>#{t['id']}</span><span class='task-title'>{t['title']}</span></td><td>{status_badge(t['status'])}</td><td>{priority_badge(t['priority'])}</td><td style='color:#94A3B8;white-space:nowrap;'>{due}</td></tr>"
            st.markdown(f'<div class="section-card" style="padding:0;overflow:hidden;"><table class="task-table"><thead><tr><th>Task</th><th>Status</th><th>Priority</th><th>Due Date</th></tr></thead><tbody>{rows}</tbody></table></div>', unsafe_allow_html=True)
            st.markdown("#### Actions")
            for t in tasks:
                cols = st.columns([5, 1, 1])
                with cols[0]: st.markdown(f"**{t['title']}** \u00b7 ID: {t['id']}")
                with cols[1]:
                    if st.button("\u270f\ufe0f Edit", key=f"edit_{t['id']}"): st.session_state[f"action_{t['id']}"] = "edit"
                with cols[2]:
                    if st.button("\U0001f5d1\ufe0f Delete", key=f"del_{t['id']}"): st.session_state[f"action_{t['id']}"] = "delete"
                action = st.session_state.get(f"action_{t['id']}")
                if action == "edit":
                    with st.expander(f"Editing: {t['title']}", expanded=True):
                        with st.form(f"edit_form_{t['id']}"):
                            new_title = st.text_input("Title", value=t["title"], max_chars=200)
                            new_desc = st.text_area("Description", value=t.get("description", ""))
                            c1, c2 = st.columns(2)
                            with c1: new_status = st.selectbox("Status", ["todo", "in_progress", "done"], index=["todo", "in_progress", "done"].index(t["status"]))
                            with c2: new_priority = st.selectbox("Priority", ["low", "medium", "high"], index=["low", "medium", "high"].index(t["priority"]))
                            due_val = date.fromisoformat(t["due_date"]) if t.get("due_date") else None
                            new_due = st.date_input("Due Date", value=due_val)
                            if st.form_submit_button("Update Task", type="primary"):
                                update_data = {"title": new_title, "description": new_desc or None, "status": new_status, "priority": new_priority, "due_date": new_due.isoformat() if new_due else None}
                                if fetch_api("PUT", f"/tasks/{t['id']}", data=update_data):
                                    st.success("Task updated!")
                                    st.session_state[f"action_{t['id']}"] = None
                                    st.rerun()
                elif action == "delete":
                    st.warning(f"Delete **{t['title']}**?")
                    dc1, dc2 = st.columns(2)
                    with dc1:
                        if st.button("Yes, Delete", key=f"confirm_{t['id']}", type="primary"):
                            if fetch_api("DELETE", f"/tasks/{t['id']}"):
                                st.success("Deleted!")
                                st.session_state[f"action_{t['id']}"] = None
                                st.rerun()
                    with dc2:
                        if st.button("Cancel", key=f"cancel_{t['id']}"):
                            st.session_state[f"action_{t['id']}"] = None
                            st.rerun()

# New Task
elif page == "New Task":
    st.markdown("### \u2795 Create New Task")
    st.markdown('<p style="color:#64748B;margin-top:-8px;margin-bottom:20px;">Fill in the details below to add a new task.</p>', unsafe_allow_html=True)
    with st.form("create_task_form"):
        title = st.text_input("Task Title *", max_chars=200, placeholder="e.g. Design new landing page")
        description = st.text_area("Description", height=120, placeholder="Add more details about this task...")
        c1, c2, c3 = st.columns(3)
        with c1: status = st.selectbox("Status", ["todo", "in_progress", "done"], format_func=lambda x: x.replace("_", " ").title())
        with c2: priority = st.selectbox("Priority", ["low", "medium", "high"], index=1, format_func=lambda x: x.title())
        with c3: due_date = st.date_input("Due Date (Optional)", value=None)
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("\u2705  Create Task", type="primary", use_container_width=True)
        if submitted:
            if not title.strip(): st.error("Title cannot be empty.")
            else:
                task_data = {"title": title.strip(), "description": description.strip() if description else None, "status": status, "priority": priority, "due_date": due_date.isoformat() if due_date else None}
                result = fetch_api("POST", "/tasks", data=task_data)
                if result:
                    st.markdown('<div style="background:rgba(34,197,94,0.08);border:1px solid rgba(34,197,94,0.2);border-radius:10px;padding:16px;text-align:center;margin-top:12px;"><span style="font-size:24px;">\U0001f389</span><br><strong style="color:#16A34A;">Task created successfully!</strong></div>', unsafe_allow_html=True)



import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# ========== Page Configuration ==========
st.set_page_config(
    page_title="🛡 TRACUP Security Assistant",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ========== Custom Styles ==========
st.markdown("""
<style>
.stChatInput { position: fixed; bottom: 1rem; left: 50%; transform: translateX(-50%); width: 85%; max-width: 800px; background: #0e1117; border: 1px solid #2a2d35; border-radius: 24px; padding: 12px 20px; }
.stChatMessage { padding: 1rem 1.5rem; border-radius: 18px; margin-bottom: 12px; }
[data-testid="stChatMessage"]:has(.user-message) { background: #1a1d25; }
[data-testid="stChatMessage"]:has(.bot-message) { background: #1a2a3a; }
.data-header {background-color: #0e1117 !important;}
div[data-testid="stDataFrame"] div[role="row"] > div[data-testid="stDataFrameRow"] { border-bottom: 1px solid #2a2d35; }
.kpi-card { border-radius: 8px; padding: 15px; background: #1a1d25; margin-bottom: 10px; text-align: center;}
.kpi-title {font-size: 0.8rem; color: #9ea6af;}
.kpi-value {font-size: 1.5rem; font-weight: bold;}
.centered {text-align: center;}
.data-table {margin-top: 15px; border-collapse: collapse; width: 100%;}
.data-table th {background-color: #1a2a3a; padding: 10px; text-align: left;}
.data-table td {padding: 10px; border-bottom: 1px solid #2a2d35;}
.data-table tr:hover {background-color: #1a1d25;}
</style>
""", unsafe_allow_html=True)


# ========== Utility Functions ==========
def is_dict_list(reply):
    return isinstance(reply, list) and reply and isinstance(reply[0], dict)


def is_flat_dict(reply):
    return (isinstance(reply, dict) and
            all(isinstance(v, (str, int, float, bool)) for v in reply.values()))


def flatten_for_display(df):
    # Convert all non-scalar cells to a readable string
    for col in df.columns:
        df[col] = df[col].apply(lambda x: str(x) if isinstance(x, (dict, list)) else x)
    return df


# ========== Display Components ==========
def display_agents(agents, title="👮 Agents", patrol=None):
    if not agents:
        st.warning("No agents data available")
        return
    if patrol:
        st.subheader(f"🛡 Agents in patrol: *{patrol}*")
    else:
        st.subheader(title)
    df = pd.json_normalize(agents, sep='_')
    if "fullName" in df.columns:
        df = df.rename(columns={"fullName": "Name"})
    if "urn" not in df.columns:
        df["urn"] = "N/A"
    df = flatten_for_display(df)
    st.dataframe(df, use_container_width=True)


def display_patrols(patrols, title="🚓 Patrols"):
    if not patrols:
        st.warning("No patrols data available")
        return
    st.subheader(title)
    df = pd.json_normalize(patrols, sep='_')
    df = flatten_for_display(df)
    st.dataframe(df, use_container_width=True)


def display_buildings(buildings, title="🏢"):
    if not buildings:
        st.warning("No buildings data available")
        return
    st.subheader("🏢 Buildings")
    df = pd.json_normalize(buildings, sep='_')
    df = flatten_for_display(df)
    st.dataframe(df, use_container_width=True)


def display_checkpoints(checkpoints, title="🛑 Checkpoints"):
    if not checkpoints:
        st.warning("No checkpoints data available")
        return
    st.subheader(title)
    df = pd.json_normalize(checkpoints, sep='_')
    df = flatten_for_display(df)
    st.dataframe(df, use_container_width=True)


def display_kpi(kpi_data):
    if not kpi_data:
        st.warning("No KPI data available")
        return
    st.subheader("📊 Performance Dashboard")
    cols = st.columns(len(kpi_data))
    for i, (k, v) in enumerate(kpi_data.items()):
        with cols[i]:
            st.markdown(f'<div class="kpi-card"><div class="kpi-title">{k}</div><div class="kpi-value">{v}</div></div>',
                        unsafe_allow_html=True)


def display_generic_table(data, title="Data"):
    if not data:
        st.warning("No data available")
        return
    st.subheader(title)
    if isinstance(data, dict):
        if is_flat_dict(data):
            df = pd.DataFrame([data])
        else:
            df = pd.json_normalize(data, sep='_')
    elif isinstance(data, list):
        if data and isinstance(data[0], dict):
            df = pd.json_normalize(data, sep='_')
        else:
            df = pd.DataFrame(data, columns=["Value"])
    else:
        st.write(data)
        return
    df = flatten_for_display(df)
    st.dataframe(df, use_container_width=True)


def display_response(content):
    # === Universal pagination removal ===
    if isinstance(content, dict) and "content" in content and isinstance(content["content"], list):
        content = content["content"]

    # Check for mutually exclusive keys
    if isinstance(content, dict):
        # 1. Buildings take precedence
        if "Buildings" in content:
            display_buildings(content["Buildings"])
        # 2. Patrol with agents (but NOT if Buildings present)
        elif "patrol" in content and "agents" in content:
            display_agents(content["agents"], patrol=content["patrol"])
        # 3. Active/Inactive agents
        elif "active agents" in content:
            display_agents(content["active agents"], "🟢 Active Agents")
        elif "inactive agents" in content:
            display_agents(content["inactive agents"], "🔴 Inactive Agents")
        # 4. Patrols
        elif "patrols" in content:
            display_patrols(content["patrols"])
        # 5. Checkpoints
        elif "Active Checkpoints" in content:
            display_checkpoints(content["Active Checkpoints"], "✅ Active Checkpoints")
        elif "Disabled Checkpoints" in content:
            display_checkpoints(content["Disabled Checkpoints"], "❌ Disabled Checkpoints")
        # 6. KPI
        elif "kpi" in content:
            display_kpi(content["kpi"])
        # 7. Agent real-time location
        elif "agent" in content and "latitude" in content and "longitude" in content:
            st.markdown(f"### 🛰 Location for *{content.get('agent', 'N/A')}*")
            st.markdown(f"- *📍Latitude:* {content.get('latitude', 'N/A')}")
            st.markdown(f"- *📍Longitude:* {content.get('longitude', 'N/A')}")
            st.markdown(f"- *🕤Time:* {content.get('time', 'N/A')}")
            st.markdown(f"- *🔋Battery:* {content.get('battery', 'N/A')}")
            st.markdown(f"- *📶Signal:* {content.get('signalStrength', content.get('signal', 'N/A'))}")
            vehicle = content.get("vehicle", {})
            if vehicle and vehicle.get("licencePlate"):
                st.markdown(
                    f"- *Vehicle:* {vehicle.get('label', 'Unknown')} (Plate: {vehicle.get('licencePlate')})")
        # 8. Fallback: generic table
        else:
            display_generic_table(content, "Information")
    elif is_dict_list(content):
        if "fullName" in content[0] or "Name" in content[0]:
            display_agents(content)
        elif "name" in content[0] and "urn" in content[0]:
            display_patrols(content)
        elif "name" in content[0] and "gps location" in content[0]:
            display_buildings(content)
        elif "Names" in content[0] or "Check in Strategy" in content[0]:
            display_checkpoints(content)
        else:
            display_generic_table(content, "Data")
    elif is_flat_dict(content):
        display_generic_table(content)
    elif isinstance(content, list):
        st.subheader("Information")
        for item in content:
            st.markdown(f"- {item}")
    elif isinstance(content, str):
        st.markdown(content, unsafe_allow_html=True)
    else:
        display_generic_table(content)


# ========== Chat History ==========
def render_chat():
    for msg in st.session_state.history:
        role = msg["role"]
        content = msg["content"]
        with st.chat_message(role):
            if role == "user":
                st.markdown(f'<div class="user-message">{content}</div>', unsafe_allow_html=True)
            else:
                display_response(content)


# ========== Session Initialization ==========
if "history" not in st.session_state:
    st.session_state.history = []

# ========== Header ==========
st.title("🛡 TRACUP Security Assistant")
st.caption("AI-powered security operations assistant | v2.1")
st.divider()

# ========== Main Chat Interface ==========
render_chat()

# ========== Centered Input Area ==========
if prompt := st.chat_input("Ask about patrols, agents, or security operations..."):
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.spinner("🔍 Analyzing security data..."):
        try:
            res = requests.post(
                "http://localhost:8000/chat",
                json={"message": prompt},
                timeout=15
            )
            bot_reply = res.json() if res.status_code == 200 else {
                "message": f"⚠ Backend error ({res.status_code})"
            }
        except Exception as e:
            bot_reply = {"message": f"🚨 Connection error: {str(e)}"}
    st.session_state.history.append({"role": "assistant", "content": bot_reply})
    st.rerun()

# ========== Footer ==========
st.divider()
st.caption(
    f"<div class='centered'>TRACUP Security Platform • AI Assistant • {datetime.now().strftime('%Y-%m-%d %H:%M')}</div>",
    unsafe_allow_html=True)

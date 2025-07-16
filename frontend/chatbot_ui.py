import streamlit as st
import requests

st.set_page_config(page_title="", page_icon="🤖", layout="centered")

st.title("🛡️ TRACUP ChatBot 🤖")
st.markdown(
    """
    Type your question below to chat with your AI assistant
    """
)

# --- Pretty print helpers ---
def pretty_print_agents(agent_list, title="Agents"):
    st.markdown(f"### 👮 {title}")
    if agent_list:
        for agent in agent_list:
            st.markdown(f"- {agent}")
    else:
        st.markdown("_No agents found._")
    st.markdown("---")

def pretty_print_patrols(patrols, active=True):
    title = "Active Patrols" if active else "Canceled/Inactive Patrols"
    st.markdown(f"### 🚓 {title}")
    if isinstance(patrols, dict):
        st.markdown(f"- **Total:** {patrols.get('Total Number(active)' if active else 'Total Number(inactive)', '?')}")
        for name, dist in zip(patrols.get('List of names', []), patrols.get('distance of each patrol in km', [])):
            st.markdown(f"- {name} ({dist} km)")
    else:
        st.markdown("_No patrols found._")
    st.markdown("---")

def pretty_print_checkpoints(checkpoints, title="Checkpoints"):
    st.markdown(f"### 🛑 {title}")
    if checkpoints:
        for cp in checkpoints:
            st.markdown(f"- **{cp['Names']}** | Strategy: `{cp['Check in Strategy']}` | Indoor: `{cp['indoor']}`")
    else:
        st.markdown("_No checkpoints found._")
    st.markdown("---")

def pretty_print_buildings(buildings):
    st.markdown(f"### 🏢 Buildings")
    for building in buildings:
        st.markdown(f"**{building['name']}**")
        st.markdown(f"- **GPS Location:** `{building['gps location']}`")
        st.markdown("**Floors:**")
        for floor in building.get('Floors', []):
            attachment = floor.get('attachment', {})
            st.markdown(
                f"  - Floor **{floor.get('number', '?')}**: "
                f"[Image]({attachment.get('url', '#')})"
                f" (Created at: {attachment.get('createdAt', '?')})"
            )
        st.markdown("---")

def pretty_print_kpi(kpi):
    st.markdown("### 📊 Dashboard / KPIs")
    st.json(kpi)
    st.markdown("---")

def pretty_print_groups(groups):
    st.markdown("### 👥 Groups")
    st.json(groups)
    st.markdown("---")

def pretty_print_preferences(preferences):
    st.markdown("### ⚙️ Preferences")
    st.json(preferences)
    st.markdown("---")

# --- Chat session state ---
if "history" not in st.session_state:
    st.session_state.history = []

# --- User input ---
user_input = st.text_input("Your message:")

if st.button("Send") and user_input.strip() != "":
    st.session_state.history.append({"role": "user", "content": user_input})

    # --- Request backend ---
    try:
        response = requests.post(
            "http://localhost:8000/chat",
            json={"message": user_input},
            timeout=10
        )
        if response.status_code == 200:
            bot_reply = response.json()
        else:
            bot_reply = {"message": "Sorry, there was an error contacting the backend."}
    except Exception as e:
        bot_reply = {"message": f"Error: {e}"}

    # Store with proper type
    st.session_state.history.append({"role": "bot", "content": bot_reply})

    st.rerun()

# --- Chat display ---
for msg in reversed(st.session_state.history):
    if msg["role"] == "user":
        st.markdown(f"**You:** {msg['content']}")
    else:
        reply = msg["content"]
        # Pretty print known responses
        if isinstance(reply, dict):
            if "active agents" in reply:
                pretty_print_agents(reply["active agents"], "Active Agents")
            elif "inactive agents" in reply:
                pretty_print_agents(reply["inactive agents"], "Inactive Agents")
            elif "Total Number(active)" in reply:
                pretty_print_patrols(reply, active=True)
            elif "Total Number(inactive)" in reply:
                pretty_print_patrols(reply, active=False)
            elif "Active Checkpoints" in reply:
                pretty_print_checkpoints(reply["Active Checkpoints"], "Active Checkpoints")
            elif "Disabled Checkpoints" in reply or "Disabled-Checkpoints" in reply:
                pretty_print_checkpoints(reply.get("Disabled Checkpoints") or reply.get("Disabled-Checkpoints"), "Disabled Checkpoints")
            elif "Buildings" in reply:
                pretty_print_buildings(reply["Buildings"])
            elif "kpi" in reply:
                pretty_print_kpi(reply["kpi"])
            elif "Groups" in reply or "Groups list" in reply:
                pretty_print_groups(reply.get("Groups") or reply.get("Groups list"))
            elif "Preferences" in reply:
                pretty_print_preferences(reply["Preferences"])
            elif "message" in reply:
                st.markdown(f"**Bot:** {reply['message']}")
            else:
                st.json(reply)
        elif isinstance(reply, list) and all(isinstance(b, dict) and 'name' in b for b in reply):
            # For legacy list-of-buildings as root
            pretty_print_buildings(reply)
        else:
            st.markdown(f"**Bot:** {reply}")

st.markdown("---")
st.caption("Built with Streamlit | FastAPI + Rasa backend")

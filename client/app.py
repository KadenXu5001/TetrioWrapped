import streamlit as st
from client_functions import getAggregatedUserStats, getRankData, getUserArchetype

st.set_page_config(page_title="Tetrio Analytics", page_icon="🕹️", layout="wide")


# --- 1. SESSION STATE INITIALIZATION ---
initial_state = {
    'player_stats': None,
    'user_name': "",
    'archetype_result': None,
    'comparison_result': None,
    'slider_apm': 1.0,
    'slider_pps': 1.0,
    'slider_vs': 1.0,
    'slider_sent': 1.0,
    'slider_recv': 1.0,
    'slider_wins': 0.5
}

for key, value in initial_state.items():
    if key not in st.session_state:
        st.session_state[key] = value

st.title("🕹️ Tetrio Performance Analytics")
st.markdown("Analyze player archetypes and compare performance against global rank averages.")

# --- 2. SIDEBAR: FETCHING DATA ---
st.sidebar.header("🔍 Player Search")
username_input = st.sidebar.text_input("Enter Tetrio Username", placeholder="e.g. osk")

if st.sidebar.button("Fetch Player Stats"):
    with st.spinner("Fetching data from Tetrio..."):
        try:
            stats = getAggregatedUserStats(username_input)
            games = stats.get("games", 1)
            
            # Process and Save
            st.session_state.player_stats = {
                "apm": round(stats.get("totalAPM", 0) / 25, 2),
                "pps": round(stats.get("totalPPS", 0) / 25, 2),
                "vs":  round(stats.get("totalVS", 0) / 25, 2),
                "sent": round(stats.get("totalGarbageSent", 0) / games, 2),
                "recv": round(stats.get("totalGarbageReceived", 0) / games, 2),
                "win": round(stats.get("wins", 0) / games, 3) if games > 0 else 0
            }
            st.session_state.user_name = username_input
            
            # Reset results for new player context
            st.session_state.archetype_result = None
            st.session_state.comparison_result = None
            
            st.sidebar.success(f"Loaded: {username_input}")
        except Exception as e:
            st.sidebar.error(f"Error fetching player: {e}")

# --- 3. PERSISTENT PLAYER PROFILE ---
if st.session_state.player_stats:
    p = st.session_state.player_stats
    st.header(f"👤 Player Profile: {st.session_state.user_name}")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("APM", p["apm"])
    col2.metric("PPS", p["pps"])
    col3.metric("VS Score", p["vs"])
    
    col4, col5, col6 = st.columns(3)
    col4.metric("Avg Sent", p["sent"])
    col5.metric("Avg Received", p["recv"])
    col6.metric("Win Rate", f"{p['win'] * 100:.1f}%")

# --- 4. RANK COMPARISON & AUTO-POPULATE ---
st.divider()
st.subheader("📊 Rank Comparison")
rank_to_check = st.selectbox("Compare your performance against:", 
                             ["X+", "X", "U", "SS", "S+", "S", "S-", "A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D"])

if st.button("Run Comparison & Update Sliders"):
    if not st.session_state.player_stats:
        st.warning("Please fetch player stats in the sidebar first!")
    else:
        try:
            with st.spinner(f"Analyzing Rank {rank_to_check}..."):
                rank_info = getRankData(rank_to_check)
                p = st.session_state.player_stats
                
                # Update Comparison Metrics Display
                st.session_state.comparison_result = {
                    "rank": rank_to_check,
                    "data": [
                        ("APM", p['apm'], rank_info.get('apm', 1)),
                        ("PPS", p['pps'], rank_info.get('pps', 1)),
                        ("VS Score", p['vs'], rank_info.get('vs', 1)),
                        
                    ]
                }

                # Update Speed & Efficiency Sliders (Player / Rank Avg)
                st.session_state["slider_apm"] = float(max(0.0, min(5.0, p['apm'] / rank_info.get('apm', 1))))
                st.session_state["slider_pps"] = float(max(0.0, min(5.0, p['pps'] / rank_info.get('pps', 1))))
                st.session_state["slider_vs"]  = float(max(0.0, min(5.0, p['vs'] / rank_info.get('vs', 1))))
                
                # Inverse Garbage Logic (Sent/Recv Ratio)
                # If Sent 100 and Recv 50 -> Sent Slider = 2.0, Recv Slider = 0.5
                sent_ratio = p['sent'] / p['recv'] if p['recv'] > 0 else p['sent']
                recv_ratio = p['recv'] / p['sent'] if p['sent'] > 0 else p['recv']
                
                st.session_state["slider_sent"] = float(max(0.0, min(5.0, sent_ratio)))
                st.session_state["slider_recv"] = float(max(0.0, min(5.0, recv_ratio)))
                
                # Win rate is absolute
                st.session_state["slider_wins"] = float(max(0.0, min(1.0, p['win'])))

                st.rerun() 
        except Exception as e:
            st.error(f"Comparison Error: {e}")

if st.session_state.comparison_result:
    comp = st.session_state.comparison_result
    cols = st.columns(3)
    for i, (label, p_val, r_avg) in enumerate(comp["data"]):
        if label == "Ranking":
            cols[i].metric(label, f"#{p_val}", f"of {r_avg} players", delta_color="off")
        else:
            diff = ((p_val - r_avg) / r_avg) * 100
            
            cols[i].metric(
                label=f"{label}", 
                value=p_val, 
                delta=f"{diff:.1f}%", 
                delta_color="normal" # Green if positive, Red if negative
            )

# --- 5. ARCHETYPE CALCULATOR ---
st.divider()
st.header("🧬 Archetype Calculator")
st.info("Sliders reflect your efficiency ratios (1.0 = Baseline).")

c1, c2, c3 = st.columns(3)
with c1:
    rel_apm = st.slider("Relative APM", 0.0, 5.0, key="slider_apm")
    rel_pps = st.slider("Relative PPS", 0.0, 5.0, key="slider_pps")
with c2:
    rel_vs = st.slider("Relative VS", 0.0, 5.0, key="slider_vs")
    rel_sent = st.slider("Garbage Sent Ratio", 0.0, 5.0, key="slider_sent", help="Sent / Received")
with c3:
    rel_recv = st.slider("Garbage Received Ratio", 0.0, 5.0, key="slider_recv", help="Received / Sent")
    rel_wins = st.slider("Win Rate", 0.0, 1.0, key="slider_wins")

if st.button("Calculate Archetype"):
    try:
        arch, sim = getUserArchetype(rel_apm, rel_pps, rel_vs, rel_sent, rel_recv, rel_wins)
        st.session_state.archetype_result = {"arch": arch, "sim": sim}
    except Exception as e:
        st.error(f"Archetype Error: {e}")

if st.session_state.archetype_result:
    res = st.session_state.archetype_result
    st.subheader(f"Result: **{res['arch']}**")
    st.progress(res['sim'])
    st.write(f"Match Similarity: **{res['sim'] * 100:.1f}%**")


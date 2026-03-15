import streamlit as st
import pandas as pd
from client_functions import getAggregatedUserStats, getRankData, getUserArchetype

st.set_page_config(page_title="Tetrio Analytics", page_icon="🕹️", layout="wide")

st.title("🕹️ Tetrio Performance Analytics")
st.markdown("Analyze player archetypes and rank distributions using the Tetrio API.")

st.sidebar.header("🔍 Player Search")
username = st.sidebar.text_input("Enter Tetrio Username", placeholder="e.g. osk")

if st.sidebar.button("Fetch Player Stats"):
    with st.spinner("Fetching data..."):
        try:
            stats = getAggregatedUserStats(username)
            #print(stats.get("totalAPM"))

            apm = round(stats.get("totalAPM",0) / 25)
            pps = round(stats.get("totalPPS",0) / 25)
            vs = round(stats.get("totalVS",0) / 25)
            st.sidebar.success(f"Loaded: {username}")
            
            # Display Player Summary in Main View
            st.header(f"Player Profile: {username}")
            col1, col2, col3 = st.columns(3)
            col1.metric("APM", apm)
            col2.metric("PPS", pps)
            col3.metric("VS Score", vs)
            
        except Exception as e:
            st.sidebar.error(f"Error: {e}")

# --- Main Section: Archetype Calculator ---
st.divider()
st.header("🧬 Archetype Calculator")
st.info("Adjust the sliders to see which playstyle archetype matches these relative stats.")

c1, c2, c3 = st.columns(3)
with c1:
    rel_apm = st.slider("Relative APM", 0.0, 5.0, 1.0, 0.1)
    rel_pps = st.slider("Relative PPS", 0.0, 5.0, 1.0, 0.1)
with c2:
    rel_vs = st.slider("Relative VS", 0.0, 5.0, 1.0, 0.1)
    rel_sent = st.slider("Garbage Sent", 0.0, 5.0, 1.0, 0.1)
with c3:
    rel_recv = st.slider("Garbage Received", 0.0, 5.0, 1.0, 0.1)
    rel_wins = st.slider("Win Rate", 0.0, 1.0, 0.5, 0.05)

if st.button("Calculate Archetype"):
    try:
        arch, similarity = getUserArchetype(
            rel_apm, rel_pps, rel_vs, rel_sent, rel_recv, rel_wins
        )
        
        st.subheader(f"Result: **{arch}**")
        st.progress(similarity)
        st.write(f"Match Similarity: **{similarity * 100:.1f}%**")
        
    except Exception as e:
        st.error(f"Failed to calculate archetype: {e}")

# --- Footer: Rank Reference ---
st.divider()
st.subheader("📊 Rank Reference")
rank_to_check = st.selectbox("Select Rank to View Stats", 
                             ["X", "S+", "S", "A+", "A", "B+", "B", "C", "D"])

if st.button("Get Rank Data"):
    try:
        rank_info = getRankData(rank_to_check)
        st.json(rank_info)
    except Exception as e:
        st.error(e)
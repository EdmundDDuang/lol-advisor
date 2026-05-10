import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recommender import get_recommendation, get_baseline_recommendation

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="LoL Beginner Advisor",
    page_icon="🎮",
    layout="wide"
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0a0e1a; }
    .stApp { background: linear-gradient(135deg, #0a0e1a 0%, #0d1b2a 100%); }
    h1, h2, h3 { color: #c89b3c !important; }
    .stButton>button {
        background: linear-gradient(90deg, #c89b3c, #a07830);
        color: #0a0e1a;
        font-weight: bold;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1.5rem;
    }
    .stButton>button:hover { opacity: 0.85; }
    .recommendation-box {
        background: #0d1b2a;
        border: 1px solid #c89b3c44;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }
    .baseline-box {
        background: #111;
        border: 1px solid #555;
        border-radius: 10px;
        padding: 1.2rem;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────
st.title("🎮 League of Legends Beginner Advisor")
st.markdown("##### Find the perfect champion and build — explained in plain language")
st.divider()

# ── Sidebar: API Key + Filters ────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    st.caption("Your key is never stored or sent anywhere except OpenAI.")

    st.divider()
    st.header("🔍 Filter Options")
    st.caption("Optional — narrow down results")

    role_filter = st.selectbox(
        "Preferred Role",
        ["Any", "top", "mid", "ADC", "support", "jungle"]
    )
    difficulty_filter = st.selectbox(
        "Difficulty",
        ["Any", "easy", "medium"]
    )
    playstyle_filter = st.selectbox(
        "Playstyle",
        ["Any", "safe", "aggressive", "tanky", "healing", "burst", "utility", "carry"]
    )

# ── Main Area ─────────────────────────────────────────────────
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("💬 Tell us what you're looking for")
    user_query = st.text_area(
        "Describe what you want in plain language:",
        placeholder='e.g. "I want an easy mid-lane champion with a safe playstyle"\n"Recommend a beginner-friendly support"\n"I want something simple to play in bot lane"',
        height=120
    )

    run_btn = st.button("🔮 Get Recommendation", use_container_width=True, disabled=not api_key)

    if not api_key:
        st.warning("Please enter your OpenAI API key in the sidebar to use the AI advisor.")

with col2:
    st.subheader("📊 Baseline (Raw Stats Only)")
    st.caption("This is what a tool like OP.GG shows — no explanation, no personalization.")

    if role_filter != "Any" or difficulty_filter != "Any" or playstyle_filter != "Any":
        baseline_role = role_filter if role_filter != "Any" else None
        baseline_diff = difficulty_filter if difficulty_filter != "Any" else None
        baseline_play = playstyle_filter if playstyle_filter != "Any" else None
        baseline_result = get_baseline_recommendation(baseline_role, baseline_diff, baseline_play)
    else:
        baseline_result = get_baseline_recommendation()

    st.markdown(baseline_result)

# ── Results ───────────────────────────────────────────────────
st.divider()

if run_btn and api_key and user_query:
    with st.spinner("🤖 Analyzing your request and finding the best champions..."):
        try:
            role = role_filter if role_filter != "Any" else None
            diff = difficulty_filter if difficulty_filter != "Any" else None
            play = playstyle_filter if playstyle_filter != "Any" else None

            result = get_recommendation(user_query, api_key, role, diff, play)

            st.subheader("✨ AI Recommendation")
            st.markdown(result)

            # Show comparison callout
            st.info(
                "💡 **Compare:** The baseline on the right shows only raw win/pick rates with no explanation. "
                "The AI advisor above explains *why* each champion fits your request and gives beginner-friendly tips."
            )

        except Exception as e:
            st.error(f"Something went wrong: {str(e)}")
            st.caption("Check that your API key is valid and you have available credits.")

elif run_btn and not user_query:
    st.warning("Please describe what you're looking for before clicking the button.")

# ── About section ─────────────────────────────────────────────
with st.expander("ℹ️ About this project"):
    st.markdown("""
    **LoL Beginner Advisor** is a GenAI tool built as a final project for BU.330.760 (Spring 2026).

    **The problem:** Beginner players struggle to choose champions because tools like OP.GG only
    show raw statistics without any explanation or personalization.

    **The solution:** This app uses GPT to turn champion data into plain-language recommendations
    tailored to what the user is actually asking for.

    **How it works:**
    1. You describe what you want in plain English
    2. The app filters the champion database by role/difficulty/playstyle
    3. GPT generates personalized recommendations with explanations and tips

    **Baseline comparison:** The right panel shows what a stats-only system would return —
    no context, no explanation, not personalized to your request.
    """)

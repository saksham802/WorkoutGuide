import streamlit as st


def load_custom_css():
    """Injects high-end, responsive dark-theme CSS into the Streamlit app."""
    custom_css = """
    <style>
        /* ==================== GLOBAL FONTS & STYLING ==================== */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            color: #E2E8F0;
        }

        /* Background & Container */
        .stApp {
            background: radial-gradient(circle at 15% 15%, rgba(14, 165, 233, 0.08) 0%, transparent 40%),
                        radial-gradient(circle at 85% 85%, rgba(16, 185, 129, 0.06) 0%, transparent 40%),
                        linear-gradient(180deg, #070B14 0%, #0B1120 100%);
            background-attachment: fixed;
        }

        .main .block-container {
            padding-top: 1.8rem;
            padding-bottom: 3.5rem;
            max-width: 1400px;
        }

        /* ==================== SIDEBAR STYLING ==================== */
        [data-testid="stSidebar"] {
            background-color: #070B14;
            border-right: 1px solid rgba(255, 255, 255, 0.07);
        }

        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            gap: 0.85rem;
        }

        /* Sidebar profile card */
        .sidebar-user-card {
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            padding: 12px 14px;
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 0.5rem;
        }
        .sidebar-user-avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
            box-shadow: 0 4px 12px rgba(6, 182, 212, 0.35);
        }
        .sidebar-user-name {
            font-weight: 700;
            font-size: 0.95rem;
            color: #F8FAFC;
            margin: 0;
            line-height: 1.2;
        }
        .sidebar-user-badge {
            font-size: 0.72rem;
            color: #10B981;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        /* ==================== BUTTONS ==================== */
        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            letter-spacing: 0.3px;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
            border: 1px solid rgba(255, 255, 255, 0.12);
            background: rgba(30, 41, 59, 0.7);
            color: #F1F5F9;
            padding: 0.55rem 1.2rem;
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
            border-color: rgba(6, 182, 212, 0.5);
            color: #38BDF8;
        }
        .stButton > button:active {
            transform: translateY(0);
        }

        /* Primary action button class */
        div[data-testid="stButton"] button[kind="primary"],
        .btn-start {
            background: linear-gradient(135deg, #06B6D4 0%, #0284C7 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 4px 16px rgba(6, 182, 212, 0.4) !important;
        }
        div[data-testid="stButton"] button[kind="primary"]:hover,
        .btn-start:hover {
            box-shadow: 0 8px 24px rgba(6, 182, 212, 0.6) !important;
            transform: translateY(-2px) !important;
        }

        /* ==================== HERO HEADER ==================== */
        .app-hero-container {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.8) 0%, rgba(30, 41, 59, 0.5) 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 18px;
            padding: 24px 28px;
            margin-bottom: 24px;
            position: relative;
            overflow: hidden;
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
        }
        .app-hero-container::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #06B6D4 0%, #10B981 50%, #8B5CF6 100%);
        }
        .hero-top-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 10px;
        }
        .hero-brand {
            display: flex;
            align-items: center;
            gap: 14px;
        }
        .hero-logo-box {
            width: 48px;
            height: 48px;
            border-radius: 14px;
            background: linear-gradient(135deg, #06B6D4 0%, #10B981 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.6rem;
            box-shadow: 0 6px 18px rgba(6, 182, 212, 0.45);
        }
        .hero-title {
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: -0.5px;
            background: linear-gradient(90deg, #F8FAFC 0%, #94A3B8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
            line-height: 1.1;
        }
        .hero-subtitle {
            font-size: 0.95rem;
            color: #94A3B8;
            margin: 0;
            font-weight: 400;
        }
        .hero-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 14px;
        }
        .tech-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(15, 23, 42, 0.7);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 4px 12px;
            font-size: 0.75rem;
            font-weight: 600;
            color: #CBD5E1;
            letter-spacing: 0.3px;
        }
        .tech-pill-active {
            border-color: rgba(16, 185, 129, 0.4);
            color: #34D399;
            background: rgba(16, 185, 129, 0.1);
        }

        /* ==================== GLASS CARDS & METRICS ==================== */
        .glass-card {
            background: linear-gradient(135deg, rgba(20, 27, 45, 0.75) 0%, rgba(15, 23, 42, 0.85) 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 20px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
            backdrop-filter: blur(12px);
            margin-bottom: 16px;
            transition: all 0.2s ease;
        }
        .glass-card:hover {
            border-color: rgba(255, 255, 255, 0.15);
        }

        .metric-hud-card {
            background: linear-gradient(145deg, rgba(17, 24, 39, 0.85) 0%, rgba(15, 23, 42, 0.95) 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 18px 20px;
            position: relative;
            overflow: hidden;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.28);
        }
        .metric-hud-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 8px;
        }
        .metric-hud-title {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            color: #94A3B8;
        }
        .metric-hud-icon {
            font-size: 1.1rem;
        }
        .metric-hud-val {
            font-family: 'JetBrains Mono', monospace;
            font-size: 2.1rem;
            font-weight: 800;
            line-height: 1.1;
            color: #F8FAFC;
        }
        .metric-hud-sub {
            font-size: 0.8rem;
            color: #64748B;
            margin-top: 4px;
        }

        /* Streamlit native metric overrides */
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, rgba(17, 24, 39, 0.75) 0%, rgba(15, 23, 42, 0.85) 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 14px;
            padding: 14px 18px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
        }
        [data-testid="stMetricLabel"] {
            font-size: 0.82rem !important;
            font-weight: 600 !important;
            color: #94A3B8 !important;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        [data-testid="stMetricValue"] {
            font-family: 'JetBrains Mono', monospace !important;
            font-size: 1.85rem !important;
            font-weight: 800 !important;
            color: #38BDF8 !important;
        }

        /* ==================== AI COACH VOICE BUBBLE ==================== */
        .coach-hud-container {
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%);
            border: 1px solid rgba(6, 182, 212, 0.3);
            border-radius: 16px;
            padding: 18px 22px;
            margin: 16px 0;
            position: relative;
            box-shadow: 0 8px 24px rgba(6, 182, 212, 0.15);
        }
        .coach-hud-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 10px;
        }
        .coach-avatar-row {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .coach-avatar {
            width: 34px;
            height: 34px;
            border-radius: 50%;
            background: linear-gradient(135deg, #06B6D4 0%, #10B981 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.1rem;
            box-shadow: 0 2px 8px rgba(6, 182, 212, 0.4);
        }
        .coach-title {
            font-weight: 700;
            font-size: 0.95rem;
            color: #F8FAFC;
        }

        /* Soundwave animation for speaking coach */
        .soundwave-box {
            display: flex;
            align-items: center;
            gap: 3px;
            height: 20px;
        }
        .soundwave-bar {
            width: 3px;
            border-radius: 2px;
            background: #06B6D4;
            animation: soundwave 1.2s infinite ease-in-out;
        }
        .soundwave-bar:nth-child(1) { height: 8px; animation-delay: 0.1s; }
        .soundwave-bar:nth-child(2) { height: 16px; animation-delay: 0.25s; }
        .soundwave-bar:nth-child(3) { height: 22px; animation-delay: 0.4s; }
        .soundwave-bar:nth-child(4) { height: 14px; animation-delay: 0.15s; }
        .soundwave-bar:nth-child(5) { height: 6px; animation-delay: 0.3s; }

        @keyframes soundwave {
            0%, 100% { transform: scaleY(0.4); opacity: 0.5; }
            50% { transform: scaleY(1.2); opacity: 1; }
        }

        .coach-quote-text {
            font-size: 1.05rem;
            font-weight: 600;
            color: #E0F2FE;
            line-height: 1.45;
            margin: 0;
            font-style: italic;
        }

        /* ==================== FORM STATUS BADGES ==================== */
        .badge-optimal {
            background: rgba(16, 185, 129, 0.15);
            border: 1px solid rgba(16, 185, 129, 0.4);
            color: #34D399;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
        }
        .badge-warning {
            background: rgba(245, 158, 11, 0.15);
            border: 1px solid rgba(245, 158, 11, 0.4);
            color: #FBBF24;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
        }
        .badge-alert {
            background: rgba(239, 68, 68, 0.15);
            border: 1px solid rgba(239, 68, 68, 0.4);
            color: #F87171;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
        }

        /* ==================== TABS STYLING ==================== */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            padding-bottom: 6px;
        }
        .stTabs [data-baseweb="tab"] {
            height: 44px;
            border-radius: 10px;
            padding: 0 18px;
            font-weight: 600;
            font-size: 0.92rem;
            color: #94A3B8;
            background: transparent;
            border: none;
            transition: all 0.2s ease;
        }
        .stTabs [data-baseweb="tab"]:hover {
            color: #F8FAFC;
            background: rgba(255, 255, 255, 0.04);
        }
        .stTabs [aria-selected="true"] {
            color: #38BDF8 !important;
            background: rgba(6, 182, 212, 0.12) !important;
            border-bottom: 2px solid #06B6D4 !important;
        }

        /* ==================== PRE-WORKOUT LAUNCHPAD ==================== */
        .launchpad-hero {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.8) 0%, rgba(30, 41, 59, 0.6) 100%);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 18px;
            padding: 40px 32px;
            text-align: center;
            box-shadow: 0 12px 36px rgba(0, 0, 0, 0.3);
            margin: 20px 0;
        }
        .launchpad-step-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-top: 28px;
            text-align: left;
        }
        .launchpad-step-card {
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 14px;
            padding: 18px;
            position: relative;
        }
        .step-number {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.85rem;
            font-weight: 800;
            color: #06B6D4;
            margin-bottom: 8px;
        }
        .step-title {
            font-size: 1rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 6px;
        }
        .step-desc {
            font-size: 0.82rem;
            color: #94A3B8;
            line-height: 1.4;
            margin: 0;
        }

        /* ==================== PROGRESS BAR ACCENTS ==================== */
        .custom-progress-track {
            background: rgba(15, 23, 42, 0.8);
            border-radius: 12px;
            height: 12px;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.08);
            margin: 10px 0;
        }
        .custom-progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #06B6D4 0%, #10B981 100%);
            border-radius: 12px;
            transition: width 0.3s ease;
        }

        /* ==================== CELEBRATION SUMMARY ==================== */
        .celebration-card {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(6, 182, 212, 0.1) 100%);
            border: 2px solid rgba(16, 185, 129, 0.5);
            border-radius: 16px;
            padding: 24px;
            text-align: center;
            margin: 16px 0;
            box-shadow: 0 8px 30px rgba(16, 185, 129, 0.2);
        }
        .celebration-title {
            font-size: 1.5rem;
            font-weight: 800;
            color: #34D399;
            margin-bottom: 8px;
        }
        .celebration-stats {
            display: flex;
            justify-content: center;
            gap: 24px;
            flex-wrap: wrap;
            margin-top: 16px;
        }
        .celebration-stat-box {
            background: rgba(15, 23, 42, 0.7);
            border-radius: 10px;
            padding: 10px 18px;
            border: 1px solid rgba(255, 255, 255, 0.08);
        }

        /* ==================== WEBRTC CAMERA HUD WRAPPER ==================== */
        div[data-testid="stWebRtc"] {
            border: 2px solid rgba(6, 182, 212, 0.4);
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 12px 32px rgba(6, 182, 212, 0.25);
            background: #0B0F17;
        }
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


def render_app_header(username=None):
    """Renders the top hero navigation and status bar using native Streamlit containers."""
    with st.container(border=True):
        col_title, col_status = st.columns([1.6, 1])
        with col_title:
            st.markdown("## ⚡ FitPulse AI")
            st.caption("Intelligent Real-Time Computer Vision Workout Coach & Form Analyzer")
        with col_status:
            st.caption("● **Vision:** MediaPipe 33-Keypoints (30+ FPS)\n\n● **Voice:** Groq LLaMA 3.3 Active")


def render_coach_feedback_box(feedback_text, is_speaking=False, voice_status=None):
    """Renders the AI Voice Coach feedback using native Streamlit callout components."""
    text = feedback_text or "Listening to your workout form... Perform your first rep to trigger coaching cues!"
    with st.container(border=True):
        st.markdown("🗣️ **AI Voice Coach (Groq LLaMA-3)**")
        st.info(f'"{text}"')
        if voice_status:
            st.caption(f"Status: {voice_status}")


def render_celebration_banner(exercise, total_reps, target_sets, target_reps, active_time_sec=0):
    """Renders a victorious workout complete card with workout statistics using native components."""
    minutes = max(active_time_sec / 60, 0.5)
    est_calories = int(minutes * 7.5)
    time_str = f"{int(active_time_sec // 60)}m {int(active_time_sec % 60)}s" if active_time_sec > 0 else "Just now"

    with st.container(border=True):
        st.success(f"🏆 **Workout Completed! Outstanding Work!**\nYou crushed your target for **{exercise}**.")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Reps", total_reps)
        c2.metric("Sets Completed", f"{target_sets} / {target_sets}")
        c3.metric("Est. Burn", f"~{est_calories} kcal")
        c4.metric("Duration", time_str)

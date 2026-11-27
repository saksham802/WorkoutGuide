import streamlit as st
from services.persistence.excercise_repo import getOrCreateUser
from services.ui.style_loader import load_custom_css


def render_login():
    """Renders a polished, professional hero onboarding and login screen using native Streamlit widgets."""
    if st.session_state.get("user_id") is not None:
        return True

    load_custom_css()

    st.title("⚡ FitPulse AI")
    st.caption("Intelligent Computer Vision Gym Coach with Real-Time Joint Kinematics, Automatic Rep Counting, and Groq LLaMA-3 Voice Feedback.")
    st.divider()

    col_left, col_right = st.columns([1.1, 1], gap="large")

    with col_left:
        with st.container(border=True):
            st.subheader("✨ Core Capabilities")
            st.markdown(
                """
                - **🎯 33-Keypoint Pose Tracking**: Powered by MediaPipe Vision. Sub-second joint angle calculations at 30+ FPS directly in your browser.
                
                - **🗣️ Real-Time AI Voice Coaching**: Instant spoken cues synthesized via Groq LLaMA 3.3 70B & Text-to-Speech to motivate and correct posture.
                
                - **📐 Biomechanical Form Analysis**: Monitors squat depth, back arch, pushup hip sagging, elbow flare, and overhead lockout precision.
                
                - **📊 Session History & Analytics**: Local SQLite storage automatically logs every completed set, rep count, and duration.
                """
            )

    with col_right:
        with st.container(border=True):
            st.subheader("👤 Athlete Profile")
            st.caption("Enter your name or load a demo profile to start your live workout session.")

            with st.form("athlete_login_form", clear_on_submit=False):
                avatar = st.selectbox(
                    "Select Avatar",
                    options=["🏋️ Athlete", "⚡ Powerlifter", "🏃 Runner", "🧘 Calisthenics", "🦾 Cyborg"],
                    index=0,
                )
                username = st.text_input(
                    "Athlete Username",
                    placeholder="e.g. Alex Hunter",
                    help="Your workout logs and history will be saved under this profile.",
                )
                submit_button = st.form_submit_button("🚀 Enter Workout Studio", use_container_width=True)

            col_demo_1, col_demo_2 = st.columns(2)
            demo_clicked = col_demo_1.button("⚡ Demo: Alex", use_container_width=True)
            demo2_clicked = col_demo_2.button("🏋️ Demo: Sarah", use_container_width=True)

            final_username = None
            if submit_button:
                if not username.strip():
                    st.error("Please enter a username to proceed.")
                    return False
                final_username = username.strip()

            if demo_clicked:
                final_username = "Alex"
                avatar = "⚡ Powerlifter"

            if demo2_clicked:
                final_username = "Sarah"
                avatar = "🏋️ Athlete"

            if final_username:
                user = getOrCreateUser(final_username)
                st.session_state["username"] = user["username"]
                st.session_state["user_id"] = user["id"]
                st.session_state["user_avatar"] = avatar.split()[0]
                st.rerun()

    st.caption("Built with Streamlit • MediaPipe Pose • OpenCV • Groq LLaMA 3.3 • gTTS")
    return False

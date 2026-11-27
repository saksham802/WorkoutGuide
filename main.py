import io
import os
import time

import pandas as pd
import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode

from services.auth.login_wall import render_login
from services.coaching.llm import LLMCoach
from services.coaching.tts import TextToSpeech
from services.coaching.voice_pipeline import VoicePipeline, autoplay_audio
from services.config.workout_config import EXERCISE_OPTIONS
from services.persistence.excercise_repo import (
    clearUserHistory,
    getExercise,
    getExerciseSummary,
    getUserStats,
    init_db,
)
from services.state.session_default import initial_session_defaults
from services.tracking.metrics import sync_metrics_update
from services.ui.style_loader import (
    load_custom_css,
    render_app_header,
    render_celebration_banner,
    render_coach_feedback_box,
)
from services.vision.video_processor import VideoProcessor


def initialize_voice_pipeline():
    """Initializes Groq LLaMA-3 voice coaching pipeline if API key is present."""
    if st.session_state.get("voice_initialized", False):
        return

    try:
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            st.session_state.voice_pipeline = None
            st.session_state.voice_status = "Add GROQ_API_KEY to your .env file to enable Groq AI voice coaching."
            st.session_state.voice_initialized = True
            return

        from groq import Groq
        client = Groq(api_key=api_key, timeout=10.0, max_retries=0)
        st.session_state.voice_pipeline = VoicePipeline(LLMCoach(client), TextToSpeech())
        st.session_state.voice_status = "⚡ Groq LLaMA 3.3 Active"
        st.session_state.voice_initialized = True
    except Exception as exc:
        st.session_state.voice_pipeline = None
        st.session_state.voice_status = f"Voice coaching offline: {exc}"
        st.session_state.voice_initialized = True


def queue_coach_event(event, exercise, metrics):
    """Dispatches a workout event to the LLM coach for real-time speech feedback."""
    if not st.session_state.get("voice_enabled", True):
        return
    pipeline = st.session_state.get("voice_pipeline")
    if pipeline is None:
        return
    try:
        result = pipeline.process_event(event=event, exercise=exercise, metrics=metrics)
    except Exception as exc:
        st.session_state.voice_status = f"Voice coaching error: {exc}"
        return
    if result:
        st.session_state.audio_to_play, st.session_state.coach_feedback = result
        if pipeline.last_error:
            st.session_state.voice_status = pipeline.last_error
        else:
            st.session_state.voice_status = "⚡ Groq LLaMA 3.3 Active"


@st.fragment(run_every="1s")
def render_live_metrics(context, exercise):
    """Fragment updating HUD metrics and audio feedback every second during active workouts."""
    sync_metrics_update(context)

    reps = st.session_state.get("reps", 0)
    current_set_reps = st.session_state.get("current_set_reps", 0)
    reps_per_set = st.session_state.get("reps_per_set", 10)
    sets_completed = st.session_state.get("sets_completed", 0)
    target_sets = st.session_state.get("target_sets", 3)
    workout_completed = st.session_state.get("workout_completed", False)
    pose_detected = st.session_state.get("pose_detected", True)
    coach_feedback = st.session_state.get("coach_feedback")
    audio_to_play = st.session_state.get("audio_to_play")
    voice_status = st.session_state.get("voice_status")

    # Autoplay synthesized coach voice if available
    is_speaking = False
    if audio_to_play:
        autoplay_audio(audio_to_play)
        st.session_state.audio_to_play = None
        is_speaking = True

    # Celebration banner when target reached
    if workout_completed:
        now_ts = time.time()
        start_ts = st.session_state.get("workout_started_at", now_ts)
        elapsed = max(int(now_ts - start_ts), 0)
        render_celebration_banner(exercise, reps, target_sets, reps_per_set, elapsed)

    # Pose detection alert
    if not pose_detected:
        st.warning("⚠️ Step into the camera view. Joints not detected.")

    # Set Progress Bar & Rep Tracker Card using native container
    pct = min(current_set_reps / max(reps_per_set, 1), 1.0)
    with st.container(border=True):
        c_m1, c_m2, c_m3 = st.columns(3)
        c_m1.metric("Set Progress", f"{current_set_reps} / {reps_per_set} reps")
        c_m2.metric("Current Set", f"Set {min(sets_completed + 1, target_sets)} of {target_sets}")
        c_m3.metric("Total Reps", reps)
        st.progress(pct, text=f"Set Completion: {int(pct * 100)}%")

    # AI Voice Coach Speech Box
    render_coach_feedback_box(coach_feedback, is_speaking=is_speaking, voice_status=voice_status)

    # Dynamic Form Angle & Quality Meters using native metrics
    st.caption("BIOMECHANICAL FORM TELEMETRY")

    if exercise == "Squats":
        knee = st.session_state.get("knee_angle", 0)
        back = st.session_state.get("back_angle", 0)
        depth = st.session_state.get("depth_status", "N/A")

        c1, c2, c3 = st.columns(3)
        c1.metric("Knee Flexion", f"{knee}°")
        c2.metric("Torso Incline", f"{back}°")
        c3.metric("Depth Status", depth)

    elif exercise == "Push-ups":
        elbow = st.session_state.get("elbow_angle", 0)
        body = st.session_state.get("body_alignment", "N/A")
        hip = st.session_state.get("hip_status", "N/A")

        c1, c2, c3 = st.columns(3)
        c1.metric("Elbow Angle", f"{elbow}°")
        c2.metric("Body Line", body)
        c3.metric("Hip Level", hip)

    elif exercise == "Shoulder Press":
        elbow = st.session_state.get("elbow_angle", 0)
        ext = st.session_state.get("extension_status", "N/A")

        c1, c2 = st.columns(2)
        c1.metric("Overhead Angle", f"{elbow}°")
        c2.metric("Lockout Status", ext)

    elif exercise == "Biceps Curls (Dumbbell)":
        elbow = st.session_state.get("elbow_angle", 0)
        shoulder = st.session_state.get("shoulder_status", "N/A")
        swing = st.session_state.get("swing_status", "N/A")

        c1, c2, c3 = st.columns(3)
        c1.metric("Elbow Flexion", f"{elbow}°")
        c2.metric("Shoulder", shoulder)
        c3.metric("Torso Momentum", swing)

    elif exercise == "Lunges":
        knee = st.session_state.get("front_knee_angle", 0)
        torso = st.session_state.get("torso_angle", 0)
        balance = st.session_state.get("balance_status", "N/A")

        c1, c2, c3 = st.columns(3)
        c1.metric("Lead Knee Angle", f"{knee}°")
        c2.metric("Torso Lean", f"{torso}°")
        c3.metric("Balance", balance)


@st.fragment(run_every="5s")
def render_workout_history(user_id):
    """Renders comprehensive workout analytics, charts, and detailed session history table."""
    stats = getUserStats(user_id)
    summary = getExerciseSummary(user_id)
    history = getExercise(user_id)

    total_time_sec = stats.get("total_time", 0)
    time_str = f"{int(total_time_sec // 60)}m {int(total_time_sec % 60)}s"

    # KPI Summary Cards with native metrics
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Workouts Logged", stats.get("session_count", 0))
    k2.metric("Total Reps", stats.get("total_reps", 0))
    k3.metric("Total Sets", stats.get("total_sets", 0))
    k4.metric("Active Time", time_str)

    # Chart Section if user has reps recorded
    if summary:
        st.subheader("📊 Volume by Exercise")
        chart_data = pd.DataFrame(
            [{"Exercise": row["exercise_name"], "Total Reps": row["total_reps"]} for row in summary]
        ).set_index("Exercise")
        st.bar_chart(chart_data, color="#06B6D4")

    # Detailed Table Section
    st.subheader("🗓️ Completed Session Log")
    if history:
        rows = []
        for r in history:
            duration_sec = r["time"]
            dur_str = f"{int(duration_sec // 60)}m {int(duration_sec % 60)}s" if duration_sec >= 60 else f"{int(duration_sec)}s"
            rows.append({
                "Date": r["created_at"],
                "Exercise": r["exercise_name"],
                "Sets": r["sets"],
                "Reps": r["reps"],
                "Active Duration": dur_str,
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, hide_index=True, use_container_width=True)

        col_dl, col_reset = st.columns([1, 1])
        with col_dl:
            csv_bytes = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Export History as CSV",
                data=csv_bytes,
                file_name="fitpulse_workout_history.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with col_reset:
            if st.button("🗑️ Clear My Workout History", use_container_width=True):
                clearUserHistory(user_id)
                st.success("History cleared.")
                st.rerun()
    else:
        st.info("🏋️‍♂️ **No workout logs recorded yet.**\nComplete your first set in the Live Workout Studio to see your performance history track here.")


def render_exercise_guide():
    """Renders the interactive Exercise Library & Biomechanical Form Reference."""
    st.subheader("📖 Exercise & Form Reference Guide")
    st.caption("Learn the target biomechanical angles, ideal camera angles, and common mistakes monitored by FitPulse AI.")

    guides = [
        {
            "name": "🏋️ Barbell / Bodyweight Squats",
            "muscles": "Quadriceps, Glutes, Hamstrings, Core",
            "camera": "Position camera side-on (sagittal plane), 6-8 ft away, hips and feet clearly visible.",
            "good_angle": "Knee flexion < 100° at bottom (thighs at least parallel to floor).",
            "cues": ["Keep chest proud and back angle > 130°", "Drive through full foot on the ascent", "Avoid knee valgus (knees caving inward)"],
        },
        {
            "name": "🤸 Standard Push-ups",
            "muscles": "Pectoralis Major, Triceps, Anterior Deltoids, Core",
            "camera": "Position camera at side / 45° angle, capturing shoulder to ankles.",
            "good_angle": "Elbow flexion < 90° at bottom; full lockout (> 160°) at the top.",
            "cues": ["Maintain rigid spine from head to heels", "Do not let hips sag or pike up into a triangle", "Tuck elbows at 45° relative to torso"],
        },
        {
            "name": "🏋️‍♂️ Overhead Shoulder Press",
            "muscles": "Anterior & Lateral Deltoids, Triceps, Upper Traps",
            "camera": "Position camera front-facing or slight 30° angle, upper body in full view.",
            "good_angle": "Elbows reach full overhead lockout (> 165°); lower to 90° at shoulder level.",
            "cues": ["Brace abdominal wall to prevent excessive lower back lumbar arch", "Press weights in a straight vertical path overhead", "Control the eccentric descent tempo"],
        },
        {
            "name": "💪 Biceps Curls (Dumbbell)",
            "muscles": "Biceps Brachii, Brachialis, Forearm Flexors",
            "camera": "Position camera at side or 45° angle, showing full arm and torso.",
            "good_angle": "Curl up until elbow angle < 45°; extend fully until > 150°.",
            "cues": ["Keep upper arms pinned to your sides — do not drift elbows forward", "Avoid using torso momentum or swinging the lower back", "Squeeze biceps hard at the peak contraction"],
        },
        {
            "name": "🦵 Walking / Static Lunges",
            "muscles": "Quadriceps, Glutes, Calves, Core Stability",
            "camera": "Position camera side-on to observe front knee angle and upright torso.",
            "good_angle": "Lead knee flexes to 90°-100°; back knee lowers near the ground.",
            "cues": ["Maintain upright torso balance without forward collapse", "Ensure front knee tracks over 2nd toe without excessive forward drift", "Step with feet hip-width apart for optimal stability"],
        },
    ]

    for g in guides:
        with st.expander(g["name"], expanded=False):
            col_g1, col_g2 = st.columns([1, 1])
            with col_g1:
                st.markdown(f"**Target Muscles:** `{g['muscles']}`")
                st.markdown(f"**Camera Setup:** {g['camera']}")
                st.markdown(f"**Target Criteria:** `{g['good_angle']}`")
            with col_g2:
                st.markdown("**Form Coaching Cues:**")
                for cue in g["cues"]:
                    st.markdown(f"- {cue}")


def render_system_architecture():
    """Renders the developer and open-source documentation tab for GitHub visitors."""
    st.subheader("🛠️ Architecture & Open-Source Overview")
    st.write(
        "FitPulse AI is an agentic, edge-first computer vision fitness assistant designed for ultra-low latency, "
        "complete privacy, and context-aware real-time coaching."
    )

    st.markdown(
        """
        ```mermaid
        flowchart LR
            A[Webcam Video Feed] -->|WebRTC Stream| B(MediaPipe Pose Landmarker)
            B -->|33 3D Joint Landmarks| C{Biomechanical Analyzers}
            C -->|Joint Angles & Kinematics| D[State Machine Rep Counter]
            D -->|Event: Set Completed / Form Fault| E[Groq LLaMA 3.3 70B Coach]
            E -->|High-energy Audio Cue| F[gTTS Speech Synthesis]
            F -->|Autoplay Audio Buffer| G[Athlete Audio Feedback]
            D -->|Workout Summary| H[(SQLite Local DB)]
        ```
        """
    )

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown("#### 🔒 Edge Privacy Guarantee")
            st.caption(
                "Zero video frames ever leave your computer. Pose tracking and landmark calculations execute "
                "locally on your CPU/GPU using MediaPipe's lightweight neural model. Only short structured text "
                "prompts are sent to Groq for voice generation."
            )
    with col2:
        with st.container(border=True):
            st.markdown("#### ⚡ Tech Stack")
            st.markdown(
                """
                - **Computer Vision:** Google MediaPipe Pose 33-Keypoints
                - **Video Streaming:** Streamlit-WebRTC (ICE / STUN protocol)
                - **LLM Inference:** Groq API (LLaMA 3.3 70B Versatile, <200ms latency)
                - **Audio Synthesis:** Google Text-to-Speech (gTTS)
                - **Persistence:** SQLite3 with relational foreign keys
                """
            )


def main():
    # ---------------- PAGE CONFIGURATION ----------------
    st.set_page_config(
        page_icon="⚡",
        page_title="FitPulse AI | Smart Real-Time Workout Coach",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ---------------- INITIALIZATION ----------------
    init_db()

    if not render_login():
        return

    initial_session_defaults()
    initialize_voice_pipeline()
    load_custom_css()

    workout_started = st.session_state.get("workout_started", False)
    username = st.session_state.get("username", "Athlete")
    user_avatar = st.session_state.get("user_avatar", "🏋️")
    user_id = st.session_state.get("user_id")

    # ---------------- SIDEBAR ----------------
    with st.sidebar:
        # User Profile Pill
        st.markdown(f"### {user_avatar} {username}")
        st.caption("● Active Athlete Profile")

        if st.button("🚪 Switch Profile", use_container_width=True, key="switch_user_btn"):
            st.session_state["user_id"] = None
            st.session_state["username"] = None
            st.session_state["workout_started"] = False
            st.rerun()

        st.divider()

        # Workout Configuration
        st.subheader("🎯 Workout Target")

        if not workout_started:
            exercise = st.selectbox(
                "Select Exercise",
                options=EXERCISE_OPTIONS,
                key="plan_exercise",
            )

            # Quick Preset Buttons
            st.caption("Workout Presets:")
            p_col1, p_col2 = st.columns(2)
            if p_col1.button("⚡ 3 × 10", use_container_width=True):
                st.session_state.plan_sets = 3
                st.session_state.plan_reps = 10
            if p_col2.button("💪 4 × 12", use_container_width=True):
                st.session_state.plan_sets = 4
                st.session_state.plan_reps = 12

            p_col3, p_col4 = st.columns(2)
            if p_col3.button("🏆 5 × 5", use_container_width=True):
                st.session_state.plan_sets = 5
                st.session_state.plan_reps = 5
            if p_col4.button("⏱️ 2 × 15", use_container_width=True):
                st.session_state.plan_sets = 2
                st.session_state.plan_reps = 15

            sets = st.number_input(
                "Target Sets",
                min_value=1,
                max_value=50,
                step=1,
                key="plan_sets",
            )
            reps = st.number_input(
                "Reps per Set",
                min_value=1,
                max_value=100,
                step=1,
                key="plan_reps",
            )

            total_goal = sets * reps
            st.caption(f"🏁 Total Goal: **{total_goal} reps** across **{sets} sets**")

            start_session_button = st.button(
                "🚀 Start Workout Session",
                use_container_width=True,
                key="start_session_button",
                type="primary",
            )

            if start_session_button:
                st.session_state["exercise_type"] = exercise
                st.session_state["target_sets"] = sets
                st.session_state["reps_per_set"] = reps

                st.session_state["reps"] = 0
                st.session_state["current_set_reps"] = 0
                st.session_state["sets_completed"] = 0
                st.session_state["last_saved_sets_completed"] = 0
                st.session_state["set_cycle_started_at"] = time.time()
                st.session_state["workout_started_at"] = time.time()
                st.session_state["workout_completed"] = False
                st.session_state["last_notified_workout_complete"] = False
                st.session_state["workout_session_id"] = time.time_ns()
                st.session_state["coach_feedback"] = f"Let's crush your {exercise} session! Get in position and begin your first rep."

                st.session_state["workout_started"] = True
                queue_coach_event("workout_started", exercise, {})
                st.rerun()

        else:
            curr_ex = st.session_state.get("exercise_type", "Exercise")
            curr_sets = st.session_state.get("target_sets", 0)
            curr_reps = st.session_state.get("reps_per_set", 0)

            with st.container(border=True):
                st.markdown(f"**🏋️ {curr_ex}**")
                st.caption(f"Target: **{curr_sets} Sets** × **{curr_reps} Reps**")

            if st.button("⏹️ End Workout Session", use_container_width=True, key="end_session_button"):
                st.session_state["workout_started"] = False
                st.rerun()

        st.divider()

        # AI Voice Preferences
        st.subheader("🔊 Audio Coaching")
        voice_on = st.toggle("Enable Voice Feedback", value=st.session_state.get("voice_enabled", True), key="voice_enabled_toggle")
        st.session_state["voice_enabled"] = voice_on

        if st.session_state.get("voice_status"):
            st.caption(f"Status: {st.session_state.voice_status}")

        if st.button("🎙️ Audition Voice Coach", use_container_width=True, key="test_voice_btn"):
            sample_text = f"Keep your core tight and maintain steady tempo. You've got this, {username}!"
            try:
                tts = TextToSpeech()
                sample_audio = tts.speak(sample_text)
                if sample_audio:
                    autoplay_audio(sample_audio)
                    st.success("Audio synthesized!")
            except Exception as e:
                st.error(f"TTS error: {e}")

        st.divider()
        st.caption("💡 **Camera Setup Checklist:**\n- Good room lighting\n- Camera at 6-8 ft distance\n- Full body / joints visible")

    # ---------------- MAIN CONTENT ----------------
    render_app_header(username=username)

    tabs = st.tabs([
        "🎥 Live Workout Studio",
        "📊 Analytics & History",
        "📖 Exercise & Form Guide",
        "🛠️ System Architecture",
    ])

    # TAB 1: Live Workout Studio
    with tabs[0]:
        if workout_started:
            exercise = st.session_state.get("exercise_type")

            col_video, col_hud = st.columns([1.1, 0.9], gap="large")

            with col_video:
                st.markdown(f"**🟢 LIVE TRACKING: {exercise.upper()}** (MediaPipe 30+ FPS)")

                context = webrtc_streamer(
                    key="exercise-analysis",
                    mode=WebRtcMode.SENDRECV,
                    video_processor_factory=VideoProcessor,
                    rtc_configuration={
                        "iceServers": [
                            {"urls": ["stun:stun.l.google.com:19302"]}
                        ]
                    },
                    media_stream_constraints={
                        "video": True,
                        "audio": False,
                    },
                    async_processing=True,
                )

                st.caption("💡 Move so your body matches the green skeletal overlay. Reps register automatically when reaching required flexion.")

            with col_hud:
                render_live_metrics(context, exercise)

        else:
            # Pre-workout launchpad
            selected_ex = st.session_state.get("plan_exercise", "Squats")
            target_sets = st.session_state.get("plan_sets", 3)
            target_reps = st.session_state.get("plan_reps", 10)

            with st.container(border=True):
                st.subheader("🚀 Ready for Your Next Session?")
                st.write("Configure your workout in the sidebar and launch your session, or jump straight in with your current preset.")

                col_s1, col_s2, col_s3 = st.columns(3)
                with col_s1:
                    with st.container(border=True):
                        st.markdown("**STEP 01: Configure Plan**")
                        st.caption("Pick your exercise, target sets & reps in the sidebar.")
                with col_s2:
                    with st.container(border=True):
                        st.markdown("**STEP 02: Position Camera**")
                        st.caption("Step 6-8 feet away so your full body or joints are detected.")
                with col_s3:
                    with st.container(border=True):
                        st.markdown("**STEP 03: AI Coaching**")
                        st.caption("Get spoken cues from Groq LLaMA-3 and live posture angle telemetry.")

            col_cta1, col_cta2, col_cta3 = st.columns([1, 1.5, 1])
            with col_cta2:
                if st.button(f"🚀 Start {selected_ex} Session ({target_sets} × {target_reps})", use_container_width=True, type="primary"):
                    st.session_state["exercise_type"] = selected_ex
                    st.session_state["target_sets"] = target_sets
                    st.session_state["reps_per_set"] = target_reps
                    st.session_state["reps"] = 0
                    st.session_state["current_set_reps"] = 0
                    st.session_state["sets_completed"] = 0
                    st.session_state["last_saved_sets_completed"] = 0
                    st.session_state["set_cycle_started_at"] = time.time()
                    st.session_state["workout_started_at"] = time.time()
                    st.session_state["workout_completed"] = False
                    st.session_state["last_notified_workout_complete"] = False
                    st.session_state["workout_session_id"] = time.time_ns()
                    st.session_state["coach_feedback"] = f"Let's crush your {selected_ex} session! Get in position and begin your first rep."
                    st.session_state["workout_started"] = True
                    queue_coach_event("workout_started", selected_ex, {})
                    st.rerun()

    # TAB 2: Analytics & Workout History
    with tabs[1]:
        render_workout_history(user_id)

    # TAB 3: Exercise Library & Form Guide
    with tabs[2]:
        render_exercise_guide()

    # TAB 4: Architecture & Developer Notes
    with tabs[3]:
        render_system_architecture()


if __name__ == "__main__":
    main()

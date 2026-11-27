import streamlit as st
import time
from services.config.workout_config import METRICS_FIELDS
from services.persistence.excercise_repo import add_exercise


def _emit_coach_event(event, exercise, metrics):
    if not st.session_state.get("voice_enabled", True):
        return
    pipeline = st.session_state.get("voice_pipeline")
    if not pipeline:
        return
    try:
        result = pipeline.process_event(event=event, exercise=exercise, metrics=metrics)
        if result:
            st.session_state.audio_to_play, st.session_state.coach_feedback = result
        st.session_state.voice_status = pipeline.last_error
    except Exception as exc:
        st.session_state.voice_status = f"Voice coaching error: {exc}"


def sync_metrics_update(context):
    if not context or not hasattr(context, "state") or not context.state.playing:
        return

    processor = getattr(context, "video_processor", None)

    if not processor:
        return

    exercise = st.session_state.get("exercise_type")

    if not exercise:
        return

    workout_id = st.session_state.get("workout_session_id")
    if workout_id is not None and hasattr(processor, "start_workout"):
        processor.start_workout(workout_id, exercise)
    else:
        processor.set_exercise(exercise)
    latest_metrics = processor.get_latest_metrics()

    if not latest_metrics:
        return

    reps = latest_metrics.get("reps", 0)

    if reps is None:
        reps = 0

    st.session_state.reps = reps

    fields = METRICS_FIELDS.get(exercise)

    if not fields:
        return

    for key, default in fields.items():
        st.session_state[key] = latest_metrics.get(key, default)

    reps_per_set = st.session_state.get("reps_per_set", 0)
    target_sets = st.session_state.get("target_sets", 0)

    if reps_per_set > 0 and target_sets > 0:
        capped_reps = min(reps, reps_per_set * target_sets)
        sets_completed = capped_reps // reps_per_set
        current_set_reps = capped_reps % reps_per_set
        workout_completed = sets_completed >= target_sets
    else:
        sets_completed = 0
        current_set_reps = 0
        workout_completed = False

    st.session_state.sets_completed = sets_completed
    st.session_state.current_set_reps = current_set_reps
    st.session_state.workout_completed = workout_completed

    last_saved_sets = st.session_state.get("last_saved_sets_completed", 0)

    if target_sets > 0 and reps_per_set > 0 and sets_completed > last_saved_sets:
        newly_completed = sets_completed - last_saved_sets
        now_ts = time.time()
        started_at = st.session_state.get("set_cycle_started_at", now_ts)
        time_taken = now_ts - started_at
        user_id = st.session_state.get("user_id", 0)

        add_exercise(user_id, exercise, newly_completed * reps_per_set, newly_completed, time_taken)

        _emit_coach_event("set_completed", exercise, latest_metrics)

        st.session_state.set_cycle_started_at = now_ts
        st.session_state.last_saved_sets_completed = sets_completed

    if workout_completed and not st.session_state.get("last_notified_workout_complete", False):
        st.session_state.last_notified_workout_complete = True

        _emit_coach_event("workout_completed", exercise, latest_metrics)

    pose_detected = latest_metrics.get("pose_detected", True)
    st.session_state.pose_detected = pose_detected

    if not pose_detected:
        _emit_coach_event(
            "no_pose_detected",
            exercise,
            {"issue": "No pose detected! Please step into the camera frame."},
        )

    _emit_coach_event("ongoing_form_check", exercise, latest_metrics)

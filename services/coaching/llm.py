import os

from services.config.workout_config import PROMPT


class LLMCoach:
    def __init__(self, groq_client, model=None):
        self.client = groq_client
        self.model = model or os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.history = []
        self.system_prompt = PROMPT

    def give_feedback(self, event, issue=None, exercise=None, metrics=None):
        details = [f"Event: {event}"]
        if exercise:
            details.append(f"Exercise: {exercise}")
        if issue:
            details.append(f"Form issue: {issue}")
        if metrics:
            safe_metrics = {
                key: value
                for key, value in metrics.items()
                if key != "pose_detected" and isinstance(value, (str, int, float, bool))
            }
            if safe_metrics:
                details.append(f"Current metrics: {safe_metrics}")

        user_message = "\n".join(details)
        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history[-10:],
            {"role": "user", "content": user_message},
        ]
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.4,
            max_tokens=100,
        )
        text = (response.choices[0].message.content or "").strip()
        if not text:
            raise RuntimeError("The language model returned an empty response.")

        self.history.extend([
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": text},
        ])
        self.history = self.history[-10:]
        return text

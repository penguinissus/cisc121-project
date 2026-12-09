"""TA Grading Queue Organizer: keeps a queue sorted by submission time with Merge Sort."""
import html
import os
import random
import time
from datetime import datetime, timedelta

import gradio as gr

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
MAX_QUEUE = 20  # keeps the animation short


# ---------- Data and validation ----------
def generate_submission():
    """Make a random submission from the past 6 hours."""
    when = datetime.now() - timedelta(seconds=random.randint(0, 6 * 3600))
    return {
        "student_id": str(random.randint(20000000, 20999999)),
        "submitted_at": when.strftime(TIME_FORMAT),
        "file_name": random.choice(["assignment1.py", "lab2.py", "project.py", "hw3.py"]),
    }


def validate_submission(student_id, submitted_at, file_name):
    """Return an error message, or None if the record is valid."""
    if not str(student_id or "").strip():
        return "Student ID is required."
    if not str(submitted_at or "").strip():
        return "Submission time is required."
    if not str(file_name or "").strip():
        return "File name is required."
    try:
        datetime.strptime(str(submitted_at).strip(), TIME_FORMAT)
    except ValueError:
        return "Time must look like 2026-12-08 14:30:00 (YYYY-MM-DD HH:MM:SS)."
    return None


# ---------- Merge Sort (records a snapshot at every step) ----------
def log_step(steps, order, comparing, merge_range, placed, message):
    """Save one snapshot of the queue so the UI can replay it."""
    if steps is not None:
        steps.append({"order": order, "comparing": comparing, "merge_range": merge_range,
                      "placed": placed, "message": message})


def merge(arr, lo, mid, hi, steps=None):
    """Merge the sorted sections arr[lo:mid] and arr[mid:hi]. Left wins ties (stable)."""
    left, right, result = arr[lo:mid], arr[mid:hi], []
    i = j = 0

    while i < len(left) and j < len(right):
        pos_left = lo + len(result)                # where the left front item sits on screen
        pos_right = pos_left + (len(left) - i)     # where the right front item sits on screen
        take_left = left[i]["submitted_at"] <= right[j]["submitted_at"]  # <= keeps ties in order

        side = "left" if take_left else "right"
        log_step(steps, arr[:lo] + result + left[i:] + right[j:] + arr[hi:],
                 (pos_left, pos_right), (lo, hi), (lo, lo + len(result)),
                 f"Compare {left[i]['student_id']} ({left[i]['submitted_at']}) with "
                 f"{right[j]['student_id']} ({right[j]['submitted_at']}): "
                 f"the {side} one is earlier (left wins ties), so it goes next.")
        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # One side is used up, so the rest of the other side is already in order
    if i < len(left) or j < len(right):
        log_step(steps, arr[:lo] + result + left[i:] + right[j:] + arr[hi:], None, (lo, hi),
                 (lo, lo + len(result)), "One side is empty, so the rest is copied over.")
        result.extend(left[i:])
        result.extend(right[j:])

    arr[lo:hi] = result
    log_step(steps, arr[:], None, (lo, hi), (lo, hi), f"Positions {lo + 1} to {hi} are now in order.")


def merge_sort(arr, lo=0, hi=None, steps=None):
    """Sort arr[lo:hi] in place: split, sort each half, merge."""
    if hi is None:
        hi = len(arr)
    if hi - lo <= 1:  # 0 or 1 items is already sorted
        return
    mid = (lo + hi) // 2
    merge_sort(arr, lo, mid, steps)
    merge_sort(arr, mid, hi, steps)
    merge(arr, lo, mid, hi, steps)


def sort_queue(queue):
    """Sort a copy of the queue. Returns (sorted_list, steps)."""
    arr, steps = queue[:], []
    log_step(steps, arr[:], None, None, None, "Start: the queue before sorting.")
    merge_sort(arr, 0, len(arr), steps)
    log_step(steps, arr[:], None, None, (0, len(arr)), "Done. The queue is in order, earliest first.")
    return arr, steps


# ---------- Showing a step ----------
COLORS = {"compare": "#ffe066", "merge": "#a5c8ff", "placed": "#9ee6a8", "idle": "white"}

LEGEND = ("<span style='background:#ffe066;border:1px solid black;padding:2px 8px'>Being compared</span> "
          "<span style='background:#a5c8ff;border:1px solid black;padding:2px 8px'>Section being merged</span> "
          "<span style='background:#9ee6a8;border:1px solid black;padding:2px 8px'>Now in order</span> "
          "<span style='border:1px solid black;padding:2px 8px'>Not involved</span>")


def row_color(n, step):
    """Pick the highlight colour for row n in this step."""
    if step["comparing"] and n in step["comparing"]:
        return COLORS["compare"]
    if step["placed"] and step["placed"][0] <= n < step["placed"][1]:
        return COLORS["placed"]
    if step["merge_range"] and step["merge_range"][0] <= n < step["merge_range"][1]:
        return COLORS["merge"]
    return COLORS["idle"]


def render_frame(steps, idx):
    """Turn one recorded step into HTML."""
    if not steps:
        return "<p>The queue is empty. Add a submission to begin.</p>"
    idx = max(0, min(int(idx), len(steps) - 1))
    step = steps[idx]
    rows = ""
    for n, rec in enumerate(step["order"]):
        rows += (f"<div style='border:1px solid black;margin:6px 0;padding:8px;background:{row_color(n, step)}'>"
                 f"{n + 1} &nbsp; {html.escape(rec['student_id'])} &nbsp; "
                 f"{html.escape(rec['submitted_at'])} &nbsp; {html.escape(rec['file_name'])}</div>")
    return f"<p>Step {idx + 1} of {len(steps)}: {html.escape(step['message'])}</p>{rows}"


# ---------- Gradio handlers ----------
# Every handler returns: (queue, steps, step slider, animation, table, status message)
def show(queue, steps, status):
    last = max(len(steps) - 1, 0)
    table = [[n + 1, r["student_id"], r["submitted_at"], r["file_name"]] for n, r in enumerate(queue)]
    return queue, steps, gr.update(maximum=max(last, 1), value=last), render_frame(steps, last), table, status


def add_record(queue, steps, record):
    """Add a record, re-sort the whole queue, and record the steps."""
    if len(queue) >= MAX_QUEUE:
        return show(queue, steps, f"The queue is full ({MAX_QUEUE} maximum). Press Reset to start over.")
    new_queue, new_steps = sort_queue(queue + [record])
    position = [n + 1 for n, r in enumerate(new_queue) if r is record][0]
    return show(new_queue, new_steps, f"Added {record['student_id']}. It landed at position "
                f"{position} of {len(new_queue)}. Use Play or the slider to watch the re-ordering.")


def add_random(queue, steps):
    return add_record(queue, steps, generate_submission())


def add_manual(queue, steps, student_id, submitted_at, file_name):
    error = validate_submission(student_id, submitted_at, file_name)
    if error:
        return show(queue, steps, f"Error: {error}")
    return add_record(queue, steps, {"student_id": str(student_id).strip(),
                                     "submitted_at": str(submitted_at).strip(),
                                     "file_name": str(file_name).strip()})


def load_sample(queue, steps):
    new_queue, new_steps = sort_queue([generate_submission() for _ in range(8)])
    return show(new_queue, new_steps, "Loaded 8 random submissions and sorted them.")


def reset(queue, steps):
    return show([], [], "Queue cleared.")


def play(steps, delay):
    """Replay every step (a generator, so the page updates after each yield)."""
    for idx in range(len(steps)):
        yield gr.update(value=idx), render_frame(steps, idx)
        time.sleep(delay)


# ---------- UI ----------
# Black and white: built-in Monochrome theme plus a few overrides.
CSS = """
/* two colours: white background, black text and outlines */
:root, .dark {
    --body-background-fill: white; --background-fill-primary: white; --background-fill-secondary: white;
    --block-background-fill: white; --input-background-fill: white; --body-text-color: black;
    --block-border-color: black; --border-color-primary: black; --input-border-color: black;
    --table-border-color: black; --table-odd-background-fill: white; --table-even-background-fill: white;
}
* { font-family: Arial, sans-serif !important; font-weight: 400 !important; }
button.lg { background: white !important; color: black !important; border: 1px solid black !important; }
button.lg:hover { background: black !important; color: white !important; }
#play { height: auto !important; align-self: stretch !important; }
footer { display: none !important; }
"""


def build_ui():
    with gr.Blocks(title="TA Grading Queue Organizer") as demo:
        gr.Markdown("# TA Grading Queue Organizer\n"
                    "The queue is kept in order, earliest submission first, using Merge Sort. "
                    "Click Add submission or Load sample data, then press Play to watch it re-order.")
        queue_state, steps_state = gr.State([]), gr.State([])

        with gr.Row():
            add_btn = gr.Button("Add submission")
            sample_btn = gr.Button("Load sample data (8)")
            reset_btn = gr.Button("Reset")
        with gr.Accordion("Add a submission manually", open=False):
            with gr.Row():
                sid = gr.Textbox(label="Student ID", placeholder="20123456")
                when = gr.Textbox(label="Submitted at", placeholder="2026-12-08 14:30:00")
                fname = gr.Textbox(label="File name", placeholder="assignment1.py")
            manual_btn = gr.Button("Add this submission")
        status = gr.Markdown("Queue is empty.")

        gr.HTML(LEGEND)
        frame = gr.HTML(render_frame([], 0))
        with gr.Row():
            slider = gr.Slider(0, 1, value=0, step=1, label="Step")
            speed = gr.Slider(0.1, 1.5, value=0.5, step=0.1, label="Seconds per step")
            play_btn = gr.Button("Play", elem_id="play", min_width=120)
        table = gr.Dataframe(headers=["Position", "Student ID", "Submitted at", "File name"],
                             value=[], interactive=False)

        out = [queue_state, steps_state, slider, frame, table, status]
        add_btn.click(add_random, [queue_state, steps_state], out)
        manual_btn.click(add_manual, [queue_state, steps_state, sid, when, fname], out)
        sample_btn.click(load_sample, [queue_state, steps_state], out)
        reset_btn.click(reset, [queue_state, steps_state], out)
        slider.input(lambda steps, i: render_frame(steps, i), [steps_state, slider], frame)
        play_btn.click(play, [steps_state, speed], [slider, frame])
    return demo


if __name__ == "__main__":
    # Render provides a PORT variable and needs 0.0.0.0; locally use 127.0.0.1
    port = os.environ.get("PORT")
    host, port = ("0.0.0.0", int(port)) if port else ("127.0.0.1", 7860)
    build_ui().launch(server_name=host, server_port=port, css=CSS, theme=gr.themes.Monochrome())
"""Gradio learning demo (not part of the project submission).
Run:  python gradio_demo.py   then open the local link.
Each tab shows ONE idea. Read the code next to the tab it builds.
"""
import time
import gradio as gr


# =====================================================================
# Plain Python functions. Gradio never touches HTML: your function just
# receives values and returns values.
# =====================================================================

# --- Lesson 1: one input -> one output ---
def greet(name):
    if not name.strip():
        return "Please type a name first."   # friendly error message
    return f"Hello, {name.strip()}!"


# --- Lesson 2: many inputs -> many outputs ---
# Parameters match the INPUTS list in order.
# Return values match the OUTPUTS list in order.
def add_and_multiply(a, b):
    return a + b, a * b


# --- Lesson 3: gr.State remembers things between clicks ---
def add_item(items, new_item):
    if not new_item.strip():
        return items, "Type something first."
    items = items + [new_item.strip()]       # make a new list with the item added
    return items, f"Added. The list now has {len(items)} item(s)."

def clear_items(items):
    return [], "Cleared."

def show_items(items):
    # Turn the list into rows for a gr.Dataframe
    return [[n + 1, text] for n, text in enumerate(items)]


# --- Lesson 4: gr.update changes a component's SETTINGS, not just its value ---
def resize_slider(new_max):
    new_max = int(new_max)
    return gr.update(maximum=new_max, value=new_max)


# --- Lesson 5: a generator (yield) updates the output many times ---
# This is how a "Play" button can replay your recorded sort steps.
def countdown(start, delay):
    for n in range(int(start), 0, -1):
        yield f"<h1 style='text-align:center'>{n}</h1>"
        time.sleep(delay)
    yield "<h1 style='text-align:center'>🎉 Done!</h1>"


# --- Lesson 6: gr.HTML shows any HTML string you build ---
# Same idea as your render_frame(): build a string of coloured rows.
def colour_rows(highlight):
    rows = ""
    for n in range(1, 6):
        colour = "rgba(255, 215, 0, 0.55)" if n == int(highlight) else "rgba(128,128,128,0.18)"
        rows += (f"<div style='padding:8px 12px;margin:4px 0;border-radius:8px;"
                 f"background:{colour};'>Row {n}</div>")
    return rows


# =====================================================================
# The UI. gr.Blocks() is the page. Components go inside it.
# Components stack top to bottom unless you wrap them in gr.Row().
# =====================================================================
with gr.Blocks(title="Gradio demo") as demo:
    gr.Markdown("# Gradio in 6 lessons\nPattern: **component → function → component**")

    # ---------------- Lesson 1 ----------------
    with gr.Tab("1. Input → output"):
        gr.Markdown("A Button's `.click()` reads the input, calls the function, shows the result.")
        name_box = gr.Textbox(label="Your name")           # input component
        greeting_box = gr.Textbox(label="Greeting")        # output component
        greet_btn = gr.Button("Greet")
        # .click(function, inputs=..., outputs=...)
        greet_btn.click(greet, inputs=name_box, outputs=greeting_box)

    # ---------------- Lesson 2 ----------------
    with gr.Tab("2. Many inputs/outputs"):
        gr.Markdown("`inputs` match the function's parameters in order; "
                    "`outputs` match its return values in order.")
        with gr.Row():                                      # Row = side by side
            a_box = gr.Number(label="a", value=3)
            b_box = gr.Number(label="b", value=4)
        with gr.Row():
            sum_box = gr.Number(label="a + b")
            product_box = gr.Number(label="a × b")
        calc_btn = gr.Button("Calculate")
        calc_btn.click(add_and_multiply, inputs=[a_box, b_box], outputs=[sum_box, product_box])

    # ---------------- Lesson 3 ----------------
    with gr.Tab("3. State (memory)"):
        gr.Markdown("Normal variables reset on every click. `gr.State` keeps a value per visitor. "
                    "Pass it in as an input and return the updated value as an output. "
                    "(This is how your queue will be stored.)")
        items_state = gr.State([])                          # invisible, starts as an empty list
        item_box = gr.Textbox(label="New item")
        with gr.Row():
            add_btn = gr.Button("Add", variant="primary")
            clear_btn = gr.Button("Clear")
        item_status = gr.Markdown("List is empty.")
        item_table = gr.Dataframe(headers=["#", "Item"], value=[], interactive=False)

        # You can chain events with .then(): first update the state, then redraw the table.
        add_btn.click(add_item, [items_state, item_box], [items_state, item_status]).then(
            show_items, items_state, item_table)
        clear_btn.click(clear_items, items_state, [items_state, item_status]).then(
            show_items, items_state, item_table)

    # ---------------- Lesson 4 ----------------
    with gr.Tab("4. gr.update"):
        gr.Markdown("Return a plain value to change what a component SHOWS. "
                    "Return `gr.update(...)` to change its settings, like a slider's maximum. "
                    "(Your step slider needs this because the step count changes each sort.)")
        max_box = gr.Number(label="New maximum", value=10)
        demo_slider = gr.Slider(0, 5, value=0, step=1, label="Slider")
        resize_btn = gr.Button("Resize slider")
        resize_btn.click(resize_slider, inputs=max_box, outputs=demo_slider)

    # ---------------- Lesson 5 ----------------
    with gr.Tab("5. Animation (yield)"):
        gr.Markdown("A function that uses `yield` instead of `return` updates the output "
                    "each time it yields. Pause with `time.sleep`. This is your Play button.")
        start_box = gr.Slider(2, 10, value=5, step=1, label="Count down from")
        delay_box = gr.Slider(0.1, 1.5, value=0.5, step=0.1, label="Seconds per step")
        count_out = gr.HTML()
        count_btn = gr.Button("▶ Play")
        count_btn.click(countdown, inputs=[start_box, delay_box], outputs=count_out)

    # ---------------- Lesson 6 ----------------
    with gr.Tab("6. HTML output"):
        gr.Markdown("`gr.HTML` displays any HTML string you build. Your `render_frame()` "
                    "does the same thing with coloured queue rows. "
                    "`.input()` fires only when the USER moves the slider; "
                    "`.change()` also fires when code changes it.")
        row_slider = gr.Slider(1, 5, value=1, step=1, label="Highlight row")
        rows_html = gr.HTML(colour_rows(1))
        row_slider.input(colour_rows, inputs=row_slider, outputs=rows_html)


if __name__ == "__main__":
    demo.launch()
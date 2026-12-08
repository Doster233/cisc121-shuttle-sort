"""Rank shuttle stops by crowd count using Merge Sort."""
from copy import deepcopy
from html import escape
import os
import gradio as gr


def merge(left, right):
    """Combine two sorted groups, placing larger counts first."""
    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        # Taking the left stop on ties preserves the original order.
        if left[i]["count"] >= right[j]["count"]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # Add the stops remaining on either side.
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def merge_sort(stops, steps):
    """Sort stops and record only splits and completed merges."""
    if len(stops) <= 1:
        return stops[:]

    middle = len(stops) // 2
    left = stops[:middle]
    right = stops[middle:]

    # deepcopy freezes the data for this step, including the dictionaries.
    steps.append(deepcopy({
        "action": "Split",
        "message": "Divide this group into a left half and a right half.",
        "left": left,
        "right": right,
        "result": [],
    }))

    left = merge_sort(left, steps)
    right = merge_sort(right, steps)
    result = merge(left, right)

    steps.append(deepcopy({
        "action": "Merge",
        "message": "Compare the front stops; take the larger count first. "
                   "On a tie, take the left stop. Append any remaining stops.",
        "left": left,
        "right": right,
        "result": result,
    }))
    return result


# --- Web interface: read input, show cards, and connect buttons. ---
SAMPLE = "Library, 12\nResidence, 35\nGym, 8\nDining Hall, 20"


def cards(stops, color):
    """Display a group of stops as colored cards."""
    content = '<div style="display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 18px">'
    index = 0
    while index < len(stops):
        stop = stops[index]
        content += (f'<div style="border:2px solid {color};border-radius:8px;'
                    f'padding:12px;color:#111827;background:#ffffff">'
                    f'<strong>{escape(stop["name"])}</strong><br>'
                    f'{stop["count"]} people</div>')
        index += 1
    return content + '</div>'


def show_step(steps, index):
    """Turn one saved step into an explanation and colored groups."""
    if not steps:
        return "Click Start sort first.", ""
    step = steps[index]
    message = f"Step {index + 1} of {len(steps)}: {step['action']}. {step['message']}"
    if index == len(steps) - 1:
        message += " This is the final step. Click Finish to complete the demonstration."
    picture = '<p><strong>Left group (blue)</strong></p>' + cards(step["left"], "#2563eb")
    picture += '<p><strong>Right group (orange)</strong></p>' + cards(step["right"], "#c2410c")
    if step["result"]:
        picture += '<p><strong>Merged result (green)</strong></p>' + cards(step["result"], "#15803d")
    return message, picture


def start_sort(text):
    """Check the input, run Merge Sort, and show its first step."""
    try:
        if not text.strip():
            raise ValueError("Enter at least one stop, for example: Library, 12")
        if len(text) > 2000:
            raise ValueError("Please keep the input under 2000 characters.")
        lines = text.strip().splitlines()
        if len(lines) > 20:
            raise ValueError("Use at most 20 stops so the demonstration stays readable.")
        stops = []
        names = []
        index = 0
        while index < len(lines):
            parts = lines[index].split(",")
            if len(parts) != 2:
                raise ValueError(f"Line {index + 1}: use stop name, count.")
            name = parts[0].strip()
            number = parts[1].strip()
            if not name or len(name) > 40:
                raise ValueError(f"Line {index + 1}: use a stop name of 1 to 40 characters.")
            if names.count(name.casefold()) > 0:
                raise ValueError(f"Line {index + 1}: each stop name must be unique.")
            if not number.isascii() or not number.isdecimal() or len(number) > 7:
                raise ValueError(f"Line {index + 1}: count must be a whole number from 0 to 1000000.")
            count = int(number)
            if count > 1000000:
                raise ValueError(f"Line {index + 1}: count must be at most 1000000.")
            stops.append({"name": name, "count": count})
            names.append(name.casefold())
            index += 1
    except ValueError as error:
        # Clear old results so an invalid new input cannot show stale rankings.
        return ([], 0, str(error), "", "",
                gr.Button(variant="primary"),
                gr.Button(value="Next step", variant="secondary", interactive=False))

    steps = []
    ranking = merge_sort(stops, steps)
    if not steps:
        steps.append({"action": "Already sorted", "message": "One stop needs no sorting.",
                      "left": [], "right": [], "result": deepcopy(ranking)})
    result = ""
    top_names = []
    index = 0
    while index < len(ranking):
        stop = ranking[index]
        result += f"{index + 1}. {stop['name']}: {stop['count']} people\n"
        if stop["count"] == ranking[0]["count"]:
            top_names.append(stop["name"])
        index += 1
    if ranking[0]["count"] == 0:
        result += "\nAll counts are zero; no extra shuttle is suggested."
    else:
        result += "\nHighest crowd (first priority): " + ", ".join(top_names)
    message, picture = show_step(steps, 0)
    return (steps, 0, message, picture, result,
            gr.Button(variant="secondary"),
            gr.Button(value="Finish" if len(steps) == 1 else "Next step",
                      variant="primary", interactive=True))


def next_step(steps, index):
    """Advance one step, stopping at the last step."""
    if not steps:
        return (0, "Click Start sort first.", "", gr.Button(variant="primary"),
                gr.Button(value="Next step", variant="secondary", interactive=False))
    if index == len(steps) - 1:
        # Finish completes the demonstration; Start becomes the replay action.
        _, picture = show_step(steps, index)
        return (index, "Finished! View the final ranking below. Click Start sort to replay.",
                picture, gr.Button(variant="primary"),
                gr.Button(value="Finished", variant="secondary", interactive=False))
    index += 1
    message, picture = show_step(steps, index)
    label = "Finish" if index == len(steps) - 1 else "Next step"
    return (index, message, picture, gr.Button(variant="secondary"),
            gr.Button(value=label, variant="primary", interactive=True))


if __name__ == "__main__":
    with gr.Blocks(title="Shuttle Stop Crowd Ranking") as demo:
        gr.Markdown("# Shuttle Stop Crowd Ranking\nRank stops by waiting passengers using **Merge Sort**.")
        entry = gr.Textbox(value=SAMPLE, lines=5, label="Stops: one name, count per line",
                           info="1-20 unique stops. Counts: whole numbers from 0 to 1000000.")
        with gr.Row():
            start = gr.Button("Start sort", variant="primary")
            next_button = gr.Button("Next step", interactive=False)
        explanation = gr.Textbox(label="Step explanation", interactive=False,
                                  value="Click Start sort to begin.")
        gr.Markdown("Blue = left group; orange = right group; green = merged result. "
                    "Each step shows the current group being processed.")
        picture = gr.HTML()
        result = gr.Textbox(label="Final ranking (highest crowd first)", lines=7, interactive=False)
        gr.Markdown("Equal counts keep their original order. Priority uses crowd count only.")

        # State remembers this visitor's steps and current position.
        steps_state = gr.State([])
        position = gr.State(0)
        outputs = [steps_state, position, explanation, picture, result, start, next_button]
        start.click(start_sort, inputs=entry, outputs=outputs)
        next_button.click(next_step, inputs=[steps_state, position],
                          outputs=[position, explanation, picture, start, next_button])
        entry.input(lambda: ([], 0, "Input changed. Click Start sort.", "", "",
                             gr.Button(variant="primary"),
                             gr.Button(value="Next step", variant="secondary", interactive=False)),
                    inputs=None, outputs=outputs)

    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", "7860")),
                share=False)

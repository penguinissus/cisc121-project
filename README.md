# CISC 121 Project (change to project title)

## Chosen Problem (1-2 Sentences)
TA Grading Queue Organizer
Data: a list of submssions (student_id, submitted_at, file_name)
New submissions can be added
User Action: click "add submission" generates a new record and keeps the queue ordered by subission time
App output: show the ordered queue and animate how items move as the queue is re-ordered.

## Chosen Algorithm (name + why it fits)
Merge sort
- its stable (keeps relative order)
- easy to visualize
- natural fit for "adding new submissions"

## Demo (gif of at least one run)

## Problem Breakdown & Computational Thinking
include a flowchart
and the 4 pillars as brief bullets

1. Decomposition
- Validate the new submission (all fields present, timestamp is valid).
- Add it to the queue.
- Split the queue into halves until each piece has 1 item.
- Merge the pieces back together, always taking the earlier timestamp.
- Show the sorted queue and replay the steps.

2. Pattern Recognition
- Split, sort, merge repeats at every level.
- Each merge repeats one loop: compare the two front items, take the earlier one.

3. Abstraction
- Shown: the queue rows, the two items being compared, and the final order.
- Hidden: the recursion stack and index details.

4. Algorithm Design
- Input: "Add submission" button (or manual entry).
- Processing: validate, add, Merge Sort, record steps.
- Output: sorted queue table and step-by-step animation.
- Data: a Python `list` of `dict` records (`student_id`, `submitted_at`, `file_name`).

## Steps to Run
(local) + requirements.txt

## Render Link

## Testing (what you tried + edge cases)

## Author & Acknowledgement (sources)
https://gradio.app/guides/quickstart
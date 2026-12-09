# CISC 121 Project: TA Grading Queue Organizer

## Chosen Problem
TA Grading Queue Organizer: A list of submissions (`student_id`, `submitted_at`, `file_name`) must stay ordered by submission time,
earliest first, even as new submissions are added. The app shows ordered queue and animates how items move as the queue is reordered.

## Chosen Algorithm
Merge sort
- It's stable which means it keeps relative order
- Preductable so it always runs in O(n log n) time
- The way merge sort works is easy to visualize
- natural fit for adding new submissions

## Demo (gif of at least one run)
<img src="demo.gif" align="center"/>

## Problem Breakdown & Computational Thinking
![flowchart](flowchart.png)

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
Requires Python 3.10 or newer
1. Download or clone this repository and open a new terminal in the project folder
2. Install the dependencies listed in `requirements.txt`
    ```
    pip install -r requirements.txt
    ```
3. Start the app:
    ```
    python app.py
    ```
4. Click to open the link that is shown in terminal

## Render Link
https://cisc121-project-7cyr.onrender.com/

## Testing (what you tried + edge cases)
|Test|Input|Expected|Actual|
|----|-----|--------|------|
|Basic example|A 14:30, B 09:15, C 11:45|B, C, A|B, C, A
|Empty queue|`[]`|`[]`|`[]`
|One item|one record|the same record|the same record
Already sorted|records in time order|unchanged|unchanged
Reverse sorted|records in reverse time order|ascending time order|ascending time order
Ties (stability)|three records with the same time|original order: first, second, third|first, second, third
Random lists|random queues of 2, 3, 7, 20 and 200 records|same result as `sorted()`|same result as `sorted()`
Input not changed|list passed to `sort_queue`|original list left as it was|original list unchanged
Steps recorded|two out-of-order records|last recorded step shows the sorted order|last step shows B, A
Empty student ID|`""`|error message|"Student ID is required."
Empty file name|spaces only|error message|"File name is required."
Bad time text|`not a time`|error message|"Time must look like 2026-12-08 14:30:00 (YYYY-MM-DD HH:MM:SS)."
Impossible date|`2026-13-45 99:00:00`|error message|same time-format error message

## Author & Acknowledgement (sources)
https://softwareengineering.stackexchange.com/questions/431480/testing-edge-cases-in-tdd
https://gradio.app/guides/quickstart
https://render.com/articles/deploy-streamlit-gradio-localhost-to-live
https://stackoverflow.com/questions/66959827/adding-a-gif-to-a-markdown-file
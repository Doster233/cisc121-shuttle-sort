# Merge Sort — Shuttle Stop Crowd Ranking

## Chosen Problem and Algorithm

This app ranks campus shuttle stops by crowd size to help decide where an extra shuttle is needed. Merge Sort divides the stops into smaller groups and merges them from highest to lowest count. It fits this problem because it sorts predictably and preserves the input order of tied stops.

Input is a list of dictionaries containing a stop name and an integer count. The app checks for unique names, 1–20 stops, and counts from 0 to 1,000,000. The input does not need to be sorted. Priority is based only on crowd size.

## Demo

![Merge Sort demonstration](screenshots/final-merge.jpg)

Click **Start sort**, then **Next step**, then **Finish**. Blue cards show the left group, orange cards the right group, and green cards the merged result. Each step shows the current group being processed.

## Problem Breakdown & Computational Thinking

- **Decomposition:** validate input, split groups, merge them, and display the ranking.
- **Pattern recognition:** repeat the same splitting and merging process on smaller groups.
- **Abstraction:** show names, counts, and group changes; hide individual pointer movements.
- **Algorithm design:** take text input, run Merge Sort, save steps, and display them through Gradio.

```mermaid
flowchart TD
    A["Enter stops"] --> B{"Valid input?"}
    B -->|No| C["Show error"]
    C --> A
    B -->|Yes| D["Split and merge groups"]
    D --> E["Save and display steps"]
    E --> F["Show final ranking"]
```

## Steps to Run

With Python 3.14.2 installed, run:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open `http://localhost:7860`, or the forwarded port 7860 in Codespaces. Keep the program running while using the app. `requirements.txt` lists the Gradio dependency.

## Testing

Eight automated tests passed. The sample ranking, navigation, and invalid input were also checked in the browser.

| Input or case | Expected result | Actual result |
|---|---|---|
| Counts 12, 35, 8, 20 | 35, 20, 12, 8; six steps | Matched |
| One stop with count 0 | Already sorted; no extra shuttle suggested | Matched |
| Equal counts | Keep original order and show all top ties | Matched |
| Empty input, negative/decimal count, duplicate name | Helpful error and cleared results | Matched |
| Already sorted or reverse-sorted input | Correct descending ranking | Matched |
| Next step and Finish | Advance correctly and stop at completion | Matched |

## Render Link

Deployment pending — add the verified Render URL before submission.

## Author & AI Acknowledgment

**Author:** Davis Wu.

ChatGPT helped implement my ideas by generating and refining the code, interface, and tests. It also helped organize and edit this README to make it clearer and more readable.


References: the CISC 121 project guidelines, [Gradio documentation](https://www.gradio.app/docs/gradio/blocks), and [Render documentation](https://render.com/docs/web-services).

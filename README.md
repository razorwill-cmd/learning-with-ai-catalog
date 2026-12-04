# Learning with AI — Official Course Marketplace Database

The open, zero-AI-cost course catalog for [**Learning with AI**](https://github.com/razorwill-cmd/learning-with-ai).

Every course in `courses/*.course.json` is a complete, full-length interactive course with:
- Structured multi-module syllabi
- Full written lessons with explanations, Mermaid diagrams, runnable Python/JS code labs, and practice exercises
- Graded 4-option module quizzes with explanations
- Hands-on module projects with rubric criteria

## How it works

1. Open **Marketplace** in your self-hosted Learning with AI app.
2. Browse or search by category, difficulty, or topic.
3. Click **Install to my library** — the app downloads the course JSON directly from this repository and imports it at **zero AI cost**.

## Structure

- `index.json` — Auto-generated searchable catalog index used by the Learning with AI Marketplace.
- `roadmap.json` — Master 500-course curriculum blueprint across 15 categories.
- `courses/<slug>.course.json` — Individual full-length course bundles (`format: "learning-with-ai-course"`, `version: 1`).
- `scripts/rebuild-index.py` — Validates all course bundles and rebuilds `index.json`.

## Contributing a course

Export any course from Learning with AI (`Export course`), place it in `courses/<slug>.course.json`, run `python3 scripts/rebuild-index.py`, and open a Pull Request.

#!/usr/bin/env python3
"""Validate all courses/*.course.json files and rebuild index.json."""
import glob
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COURSES_DIR = os.path.join(ROOT, "courses")
INDEX_PATH = os.path.join(ROOT, "index.json")
VALID_PART_TYPES = {"explanation", "code", "exercise", "diagram", "image", "video"}

def validate_course(path, data):
    errors = []
    if data.get("format") != "learning-with-ai-course":
        errors.append("missing/invalid format")
    c = data.get("course")
    if not isinstance(c, dict):
        return ["missing course object"]
    if not c.get("title") or not c.get("topic"):
        errors.append("missing title or topic")
    mods = c.get("modules")
    if not isinstance(mods, list) or not mods:
        errors.append("no modules")
        return errors
    for mi, m in enumerate(mods):
        if not m.get("title"):
            errors.append(f"module {mi} missing title")
        lessons = m.get("lessons") or []
        if not lessons:
            errors.append(f"module {mi} has no lessons")
        for li, l in enumerate(lessons):
            if not l.get("title"):
                errors.append(f"m{mi}.l{li} missing title")
            parts = l.get("contentParts") or []
            if not parts:
                errors.append(f"m{mi}.l{li} has no contentParts")
            for pi, p in enumerate(parts):
                if p.get("type") not in VALID_PART_TYPES:
                    errors.append(f"m{mi}.l{li}.p{pi} invalid type {p.get('type')}")
    return errors

def main():
    files = sorted(glob.glob(os.path.join(COURSES_DIR, "*.course.json")))
    entries = []
    categories = {}
    had_errors = False

    for path in files:
        slug = os.path.basename(path).replace(".course.json", "")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        errs = validate_course(path, data)
        if errs:
            print(f"INVALID {slug}: {', '.join(errs)}", file=sys.stderr)
            had_errors = True
            continue
        meta = data.get("meta") or {}
        c = data["course"]
        mods = c.get("modules") or []
        lesson_count = sum(len(m.get("lessons") or []) for m in mods)
        quiz_count = sum(len(m.get("quiz") or []) for m in mods)
        project_count = sum(1 for m in mods if isinstance(m.get("project"), dict))
        has_code = any(
            p.get("type") == "code"
            for m in mods for l in (m.get("lessons") or []) for p in (l.get("contentParts") or [])
        )
        has_diagrams = any(
            p.get("type") == "diagram"
            for m in mods for l in (m.get("lessons") or []) for p in (l.get("contentParts") or [])
        )
        cat = meta.get("category") or "General"
        categories[cat] = categories.get(cat, 0) + 1
        entries.append({
            "id": meta.get("id") or slug,
            "slug": slug,
            "title": c["title"],
            "topic": c["topic"],
            "category": cat,
            "level": meta.get("level") or "All Levels",
            "hours": meta.get("hours") or max(2, round(lesson_count * 0.25)),
            "summary": meta.get("summary") or (mods[0].get("description") if mods else ""),
            "tags": meta.get("tags") or [],
            "featured": bool(meta.get("featured")),
            "modulesCount": len(mods),
            "lessonsCount": lesson_count,
            "quizCount": quiz_count,
            "projectsCount": project_count,
            "hasCode": has_code,
            "hasDiagrams": has_diagrams,
            "modules": [{"title": m["title"], "lessonsCount": len(m.get("lessons") or [])} for m in mods],
            "file": f"courses/{slug}.course.json",
            "updatedAt": data.get("exportedAt") or datetime.now(timezone.utc).isoformat(),
        })

    if had_errors:
        sys.exit(1)

    entries.sort(key=lambda e: (not e["featured"], e["category"], e["title"]))
    index = {
        "version": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "totalCourses": len(entries),
        "targetCourses": 500,
        "categories": [{"name": k, "count": v} for k, v in sorted(categories.items())],
        "courses": entries,
    }
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    print(f"Rebuilt index.json with {len(entries)} validated courses across {len(categories)} categories.")

if __name__ == "__main__":
    main()

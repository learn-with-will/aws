"""Regenerate the course's generated files from revamp/outline.json.

    python revamp/build.py

Writes content/topics.json, content/legacy.json and revamp/OUTLINE.md, and, when the
per-chapter sources exist, quiz/questions.json (from revamp/quiz/*.json) and
content/glossary.json (from revamp/glossary/*.json).

Checks: every one of the 96 old bites is used exactly once (as a lesson slug or an alias),
every old React lesson maps to lessons that draw from it, no alias collides with a lesson
slug or a legacy slug, and every written lesson's front-matter (topic, kind, aliases)
matches the outline.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
KINDS = {"concept": "Concept", "task": "How-to", "build": "Project", "troubleshoot": "Fix it"}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    data = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip()
    return data


def parse_list(value):
    value = (value or "").strip()
    if not value.startswith("["):
        return []
    return [x.strip() for x in value.strip("[]").split(",") if x.strip()]


def main():
    outline = json.loads((ROOT / "revamp" / "outline.json").read_text(encoding="utf-8"))
    chapters = outline["chapters"]
    bites = json.loads((ROOT / "revamp" / "old" / "bites.json").read_text(encoding="utf-8"))
    lessons = [(c, l) for c in chapters for l in c["lessons"]]
    errors = []

    slugs = [l["slug"] for _, l in lessons]
    if len(slugs) != len(set(slugs)):
        errors.append("duplicate lesson slug")
    legacy_slugs = {e["slug"] for e in outline["legacy"]}

    seen = {}
    for c, l in lessons:
        names = ([l["slug"]] if l["slug"] in bites else []) + l["aliases"]
        for a in l["aliases"]:
            if a not in bites:
                errors.append(f"{l['slug']}: alias {a} is not an old bite")
            if a in slugs:
                errors.append(f"{l['slug']}: alias {a} collides with a lesson slug")
            if a in legacy_slugs:
                errors.append(f"{l['slug']}: alias {a} collides with a legacy slug")
        for n in names:
            if n in seen:
                errors.append(f"bite {n} used by {seen[n]} and {l['slug']}")
            seen[n] = l["slug"]
    unused = sorted(set(bites) - set(seen))
    if unused:
        errors.append(f"old bites not used: {unused}")

    for e in outline["legacy"]:
        for s in e["lessons"]:
            les = next((l for _, l in lessons if l["slug"] == s), None)
            if les is None:
                errors.append(f"legacy L{e['n']}: unknown lesson {s}")
            elif e["n"] not in les["from"]:
                errors.append(f"legacy L{e['n']}: {s} does not draw from it")
    if sorted(e["n"] for e in outline["legacy"]) != list(range(1, 25)):
        errors.append("legacy must list old React lessons 1-24")

    lesson_dir = ROOT / "content" / "lessons"
    written = {p.stem for p in lesson_dir.glob("*.md")} if lesson_dir.exists() else set()
    for c, l in lessons:
        if l["slug"] not in written:
            continue
        fm = front_matter(lesson_dir / f"{l['slug']}.md")
        if fm.get("topic") != c["id"]:
            errors.append(f"{l['slug']}.md: topic {fm.get('topic')} != {c['id']}")
        if fm.get("kind") != l["kind"]:
            errors.append(f"{l['slug']}.md: kind {fm.get('kind')} != {l['kind']}")
        if sorted(parse_list(fm.get("aliases"))) != sorted(l["aliases"]):
            errors.append(f"{l['slug']}.md: aliases differ from the outline")
    stray = written - set(slugs)
    if stray:
        errors.append(f"lesson files not in the outline: {sorted(stray)}")

    topics = [
        {"id": c["id"], "title": c["title"], "blurb": c["blurb"], "order": c["n"],
         "track": c["track"], "lessons": [l["slug"] for l in c["lessons"]]}
        for c in chapters
    ]
    write_json(ROOT / "content" / "topics.json", topics)

    legacy = [
        {"id": f"lesson-{e['n']:02d}", "slug": e["slug"], "title": e["title"], "lessons": e["lessons"]}
        for e in outline["legacy"]
    ]
    write_json(ROOT / "content" / "legacy.json", legacy)

    quiz_dir = ROOT / "revamp" / "quiz"
    if quiz_dir.exists() and any(quiz_dir.glob("*.json")):
        order = {c["id"]: c["n"] for c in chapters}
        bank = []
        for f in sorted(quiz_dir.glob("*.json"), key=lambda p: order.get(p.stem, 99)):
            bank.extend(json.loads(f.read_text(encoding="utf-8")))
        write_json(ROOT / "quiz" / "questions.json", bank)
    gloss_dir = ROOT / "revamp" / "glossary"
    if gloss_dir.exists() and any(gloss_dir.glob("*.json")):
        terms = []
        for f in sorted(gloss_dir.glob("*.json")):
            terms.extend(json.loads(f.read_text(encoding="utf-8")))
        terms.sort(key=lambda t: t["term"].lower())
        write_json(ROOT / "content" / "glossary.json", terms)

    old = {e["n"]: e["slug"] for e in outline["legacy"]}
    out = ["# AWS course outline", "",
           "Generated from `revamp/outline.json` by `revamp/build.py`. Status: ⬜ to write, ✅ written and checked.",
           "\"Old bites\" become `aliases` (old URLs and progress move to the new lesson); \"Old lessons\" are the React-era lessons in `legacy.json`.", ""]
    for t in outline["tracks"]:
        out += [f"## Track: {t['title']} ({t['level']})", "", f"_{t['blurb']}_", ""]
        for c in (c for c in chapters if c["track"] == t["id"]):
            out += [f"### {c['n']}. {c['title']}", "", f"_{c['blurb']}_", "",
                    "| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |",
                    "|---|---|---|---|---|---|---|---|"]
            for i, l in enumerate(c["lessons"], 1):
                names = ([l["slug"]] if l["slug"] in bites else []) + l["aliases"]
                bites_col = ", ".join(f"`{n}`" for n in names) or "*(new)*"
                old_col = ", ".join(f"L{n}" for n in l["from"])
                status = "✅" if l["slug"] in written else "⬜"
                out.append(f"| {c['n']}.{i} | **{l['title']}** | `{l['slug']}` | {KINDS[l['kind']]} | {l['content']} | {bites_col} | {old_col} | {status} |")
            out.append("")
    out += ["## Old React lessons", "", "| Old | Slug | New lessons |", "|---|---|---|"]
    for e in outline["legacy"]:
        out.append(f"| L{e['n']} | `{old[e['n']]}` | {', '.join(e['lessons'])} |")
    out += ["", f"**{len(chapters)} chapters, {len(slugs)} lessons**, {len(written & set(slugs))} written."]
    (ROOT / "revamp" / "OUTLINE.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"{len(chapters)} chapters, {len(slugs)} lessons, {len(written & set(slugs))} written; "
          f"all {len(bites)} old bites and 24 old lessons used")


if __name__ == "__main__":
    main()

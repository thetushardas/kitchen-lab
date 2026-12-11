"""Offline mock model used to test the pipeline without network access."""
import json, re

_state = {"n": 0}


def _body(topic, bad=False):
    parts = ["<p>Short answer: decide by your cooking habits, counter space and budget, then verify details with the maker. This guide helps you do that calmly.</p>"]
    for i in range(1, 6):
        parts.append(f"<h2>Step {i}: consider factor number {i} for {topic}</h2>")
        for j in range(1, 5):
            parts.append(f"<p>When thinking about {topic}, factor {i} detail {j} matters because households differ in size, cooking style, storage and "
                         f"frequency of use, so weigh point {i}.{j} against your own routine and write down what you actually need.</p>")
        parts.append(f"<ul><li>Checklist item {i}a for {topic}</li><li>Checklist item {i}b for {topic}</li></ul>")
    parts.append("<h2>What to verify before you decide</h2><p>This guide is general and cannot replace the manufacturer's manual. Confirm specifications and safety guidance yourself.</p>")
    if bad:
        parts.append("<p>Good options start around \u20b92,500 and 40% of buyers regret impulse purchases.</p>")
    return "".join(parts)


def respond(system, prompt):
    if "Plan " in prompt and "article topics" in prompt:
        return json.dumps({"topics": [{"question": f"How to choose kitchen item {i}", "category": "Smart Kitchen"} for i in range(1, 4)]})
    if "strict fact-checking editor" in prompt:
        return json.dumps({"verdict": "pass", "issues": []})
    if "Revise the article" in prompt:
        return json.dumps({"title": "How to choose kitchen item one wisely", "slug": "how-to-choose-kitchen-item-one", "meta_description": "A practical decision guide for choosing kitchen item one, with checklists and the limits of general advice.",
                           "content_html": _body("kitchen item one"), "products": [{"label": "Compare kitchen item one", "query": "kitchen item one"}]})
    if "Write one original" in prompt:
        return json.dumps({"title": "How to choose kitchen item one wisely", "slug": "how-to-choose-kitchen-item-one", "meta_description": "A practical decision guide.",
                           "content_html": _body("kitchen item one", bad=True), "products": [{"label": "Compare kitchen item one", "query": "kitchen item one"}]})
    return "{}"

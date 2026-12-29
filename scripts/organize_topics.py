#!/usr/bin/env python3
"""Mirror each LeetCode solution into every matching topic folder."""
from __future__ import annotations

import json
import re
import shutil
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(".")
GRAPHQL_URL = "https://leetcode.com/graphql/"
QUERY = """
query questionTopics($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionId
    title
    titleSlug
    topicTags { name slug }
  }
}
"""

TOPIC_FOLDER_NAMES = {
    "array": "Arrays",
    "arrays": "Arrays",
    "string": "Strings",
    "strings": "Strings",
    "hash table": "Hashing",
    "hashing": "Hashing",
    "linked list": "Linked_List",
    "two pointers": "Two_Pointers",
    "binary search": "Binary_Search",
    "sliding window": "Sliding_Window",
    "stack": "Stack",
    "queue": "Queue",
    "tree": "Trees",
    "trees": "Trees",
    "binary tree": "Trees",
    "graph": "Graphs",
    "graphs": "Graphs",
    "dynamic programming": "Dynamic_Programming",
    "heap (priority queue)": "Heap_Priority_Queue",
    "priority queue": "Heap_Priority_Queue",
    "backtracking": "Backtracking",
    "greedy": "Greedy",
    "sorting": "Sorting",
    "math": "Math",
    "bit manipulation": "Bit_Manipulation",
    "database": "Database",
    "trie": "Trie",
    "union find": "Union_Find",
    "simulation": "Simulation",
}

PROBLEM_DIR = re.compile(r"^\d{1,5}-.+")


def title_slug(problem_dir: Path) -> str | None:
    readme = problem_dir / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8", errors="ignore")
        match = re.search(r"leetcode\.com/problems/([a-z0-9-]+)", text, re.I)
        if match:
            return match.group(1).lower()
    match = re.match(r"^\d{1,5}-(.+)$", problem_dir.name)
    return match.group(1).lower() if match else None


def get_topic_tags(slug: str) -> list[str]:
    payload = {
        "query": QUERY,
        "variables": {"titleSlug": slug},
        "operationName": "questionTopics",
    }
    request = urllib.request.Request(
        GRAPHQL_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "leetcode-daily-topic-organizer",
            "Referer": f"https://leetcode.com/problems/{slug}/",
        },
        method="POST",
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                result = json.loads(response.read().decode("utf-8"))
            question = (result.get("data") or {}).get("question")
            if not question:
                raise ValueError(f"LeetCode returned no question data for {slug}")
            return [tag["name"] for tag in question.get("topicTags", []) if tag.get("name")]
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt == 2:
                print(f"WARNING: Could not fetch tags for {slug}: {exc}")
                return []
            time.sleep(2 ** attempt)
    return []


def folder_for_topic(topic: str) -> str:
    normalized = topic.strip().lower()
    if normalized in TOPIC_FOLDER_NAMES:
        return TOPIC_FOLDER_NAMES[normalized]
    safe = re.sub(r"[^A-Za-z0-9]+", "_", topic.strip()).strip("_")
    return safe or "Other"


def main() -> None:
    problem_dirs = sorted(
        path for path in ROOT.iterdir()
        if path.is_dir()
        and PROBLEM_DIR.match(path.name)
        and not path.name.startswith(".")
    )
    if not problem_dirs:
        print("No LeetHub-style problem folders found; nothing to organize.")
        return

    copied = 0
    for problem_dir in problem_dirs:
        slug = title_slug(problem_dir)
        if not slug:
            print(f"SKIP: Could not identify LeetCode slug in {problem_dir}")
            continue

        solutions = sorted(
            path for path in problem_dir.glob("*.py")
            if path.is_file() and path.name != "__init__.py"
        )
        if not solutions:
            print(f"SKIP: No Python solution found in {problem_dir}")
            continue

        tags = get_topic_tags(slug)
        if not tags:
            print(f"SKIP: No topic tags available for {slug}")
            continue

        for tag in tags:
            topic_dir = ROOT / folder_for_topic(tag)
            topic_dir.mkdir(parents=True, exist_ok=True)
            for solution in solutions:
                destination = topic_dir / solution.name
                if not destination.exists() or destination.read_bytes() != solution.read_bytes():
                    shutil.copy2(solution, destination)
                    copied += 1
                    print(f"COPIED: {solution} -> {destination}")

        print(f"OK: {problem_dir.name}: {', '.join(tags)}")

    print(f"Finished. Added or updated {copied} topic solution file(s).")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Lightweight CLI for the xhs-ai-pm content system."""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from datetime import date
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TOPICS = PROJECT_ROOT / "data" / "topics.csv"
DEFAULT_POSTS = PROJECT_ROOT / "data" / "posts.csv"
DEFAULT_DRAFTS = PROJECT_ROOT / "drafts"
DEFAULT_TEMPLATES = PROJECT_ROOT / "templates"

PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2}


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise SystemExit(f"File not found: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise SystemExit(f"CSV has no header: {path}")
        return [{key: (value or "").strip() for key, value in row.items()} for row in reader]


def priority_key(row: dict[str, str]) -> tuple[int, str]:
    priority = row.get("优先级", "").upper()
    return (
        PRIORITY_ORDER.get(priority, 99),
        row.get("编号", ""),
    )


def command_plan_week(args: argparse.Namespace) -> None:
    rows = sorted(read_csv(args.topics), key=priority_key)
    selected_topics = rows[: args.limit]

    print("选题优先级排序")
    print()

    if selected_topics:
        for index, row in enumerate(selected_topics, 1):
            print(format_topic(index, row))
            print()
    else:
        print("- 暂无选题，请补充 data/topics.csv。")


def format_topic(index: int, row: dict[str, str]) -> str:
    lines = [
        f"{index}. [{row.get('优先级', '未分级')}] {row.get('编号', '')} {row.get('选题', '')}",
        f"   大方向：{row.get('大方向', '')}",
        f"   目标读者：{row.get('目标读者', '')}",
        f"   素材依据：{row.get('素材依据', '')}",
        f"   读者价值：{row.get('读者价值', '')}",
        f"   优先级理由：{row.get('优先级理由', '')}",
    ]
    return "\n".join(lines)


def find_topic(rows: list[dict[str, str]], topic_id: str) -> dict[str, str] | None:
    normalized = topic_id.strip().upper()
    for row in rows:
        if row.get("编号", "").strip().upper() == normalized:
            return row
    return None


def slugify(text: str) -> str:
    ascii_text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()
    if ascii_text:
        return ascii_text[:60]

    # Keep Chinese titles usable without external transliteration dependencies.
    compact = re.sub(r"\s+", "-", text.strip())
    compact = re.sub(r"[\\/:*?\"<>|]+", "", compact)
    return compact[:40] or "draft"


def command_new_draft(args: argparse.Namespace) -> None:
    template_path = DEFAULT_TEMPLATES / f"{args.template}.md"
    if not template_path.exists():
        raise SystemExit(f"Template not found: {template_path}")

    topic: dict[str, str] | None = None
    title = args.title
    if args.topic_id:
        topic = find_topic(read_csv(args.topics), args.topic_id)
        if topic is None:
            raise SystemExit(f"Topic not found: {args.topic_id}")
        if not title:
            title = topic.get("选题", "")

    if not title:
        raise SystemExit("Please provide --title or a valid --topic-id.")

    DEFAULT_DRAFTS.mkdir(parents=True, exist_ok=True)

    today = date.today().isoformat()
    filename = f"{today}-{slugify(title)}.md"
    draft_path = DEFAULT_DRAFTS / filename
    if draft_path.exists() and not args.force:
        raise SystemExit(f"Draft already exists: {draft_path}")

    template = template_path.read_text(encoding="utf-8")
    content = template.replace("{{ title }}", title)

    metadata = [
        "---",
        f"title: {title}",
        f"created_at: {today}",
        f"template: {args.template}",
    ]
    if topic:
        metadata.extend(
            [
                f"topic_id: {topic.get('编号', '')}",
                f"direction: {topic.get('大方向', '')}",
                f"target_reader: {topic.get('目标读者', '')}",
                f"priority: {topic.get('优先级', '')}",
            ]
        )
    elif args.topic_id:
        metadata.append(f"topic_id: {args.topic_id}")
    metadata.append("status: draft")
    metadata.append("---")
    metadata.append("")
    if topic:
        metadata.extend(
            [
                "## 选题依据",
                "",
                f"- 素材依据：{topic.get('素材依据', '')}",
                f"- 读者价值：{topic.get('读者价值', '')}",
                f"- 内容角度：{topic.get('内容角度', '')}",
                f"- 优先级：{topic.get('优先级', '')}",
                f"- 优先级理由：{topic.get('优先级理由', '')}",
                "",
            ]
        )

    draft_path.write_text("\n".join(metadata) + "\n" + content, encoding="utf-8")
    print(f"Created draft: {draft_path.relative_to(PROJECT_ROOT)}")


def command_review_posts(args: argparse.Namespace) -> None:
    rows = read_csv(args.posts)
    if not rows:
        print("暂无发布记录。发布后请更新 data/posts.csv。")
        return

    totals = Counter()
    signals: list[str] = []

    for row in rows:
        totals["posts"] += 1
        totals["likes"] += parse_int(row.get("likes", ""))
        totals["collects"] += parse_int(row.get("collects", ""))
        totals["comments"] += parse_int(row.get("comments", ""))
        totals["followers_delta"] += parse_int(row.get("followers_delta", ""))
        signal = row.get("opportunity_signal", "")
        if signal:
            signals.append(f"- {row.get('title', '未命名')}: {signal}")

    print("发布记录汇总")
    print()
    print(f"- 内容数: {totals['posts']}")
    print(f"- 点赞: {totals['likes']}")
    print(f"- 收藏: {totals['collects']}")
    print(f"- 评论: {totals['comments']}")
    print(f"- 粉丝变化: {totals['followers_delta']}")
    print()
    print("机会信号")
    if signals:
        print("\n".join(signals))
    else:
        print("- 暂无记录")


def parse_int(value: str) -> int:
    try:
        return int(value.strip() or "0")
    except ValueError:
        return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage lightweight XHS AI PM content workflow."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_week = subparsers.add_parser("plan-week", help="Generate a weekly content plan.")
    plan_week.add_argument("--topics", type=Path, default=DEFAULT_TOPICS)
    plan_week.add_argument("--limit", type=int, default=3)
    plan_week.set_defaults(func=command_plan_week)

    new_draft = subparsers.add_parser("new-draft", help="Create a draft from a template.")
    new_draft.add_argument("--title")
    new_draft.add_argument(
        "--template",
        choices=["xhs_note", "project_retrospective"],
        default="xhs_note",
    )
    new_draft.add_argument("--topic-id")
    new_draft.add_argument("--topics", type=Path, default=DEFAULT_TOPICS)
    new_draft.add_argument("--force", action="store_true")
    new_draft.set_defaults(func=command_new_draft)

    review_posts = subparsers.add_parser("review-posts", help="Summarize post metrics.")
    review_posts.add_argument("--posts", type=Path, default=DEFAULT_POSTS)
    review_posts.set_defaults(func=command_review_posts)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

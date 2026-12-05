import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import requests

REPO = os.getenv("GITHUB_REPOSITORY", "AikunSharipqyzy/CafeFlow")
GH_TOKEN = os.getenv("GH_TOKEN", "")


def fetch_github_facts(repo: str) -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if GH_TOKEN:
        headers["Authorization"] = f"Bearer {GH_TOKEN}"

    issues_resp = requests.get(
        f"https://api.github.com/repos/{repo}/issues",
        headers=headers,
        params={"state": "all", "per_page": 100},
        timeout=20,
    )
    issues_resp.raise_for_status()
    items = issues_resp.json()

    dep_resp = requests.get(
        f"https://api.github.com/repos/{repo}/deployments",
        headers=headers,
        params={"per_page": 20},
        timeout=20,
    )
    deployments = [] if dep_resp.status_code == 404 else dep_resp.json()
    if dep_resp.status_code not in (200, 404):
        dep_resp.raise_for_status()

    open_items, closed_items, in_progress, blocked = [], [], [], []
    for item in items:
        labels = {lbl["name"].lower() for lbl in item.get("labels", [])}
        row = {
            "number": item.get("number"),
            "title": item.get("title"),
            "is_pr": "pull_request" in item,
            "state": item.get("state"),
            "updated_at": item.get("updated_at"),
            "closed_at": item.get("closed_at"),
        }
        if item.get("state") == "open":
            open_items.append(row)
            if any(k in labels for k in ("in progress", "in-progress", "doing", "wip")):
                in_progress.append(row)
            if any(k in labels for k in ("blocked", "blocker")):
                blocked.append(row)
        else:
            closed_items.append(row)

    return {
        "source": "github_api",
        "repository": repo,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "counts": {
            "total": len(items),
            "open": len(open_items),
            "closed": len(closed_items),
            "in_progress": len(in_progress),
            "blocked": len(blocked),
            "deployments": len(deployments),
        },
        "open_items": open_items,
        "closed_items": closed_items,
        "in_progress_items": in_progress,
        "blocked_items": blocked,
        "deployments": deployments,
    }


def fetch_local_facts(base_dir: Path = Path(".")) -> dict:
    py_files = sorted(
        str(p.relative_to(base_dir))
        for p in base_dir.rglob("*.py")
        if not any(part in {"venv", ".venv", "__pycache__", "node_modules"} for part in p.parts)
    )
    return {
        "source": "local_files_fallback",
        "repository": REPO,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "counts": {
            "total": len(py_files),
            "open": len(py_files),
            "closed": 0,
            "in_progress": 0,
            "blocked": 0,
            "deployments": 0,
        },
        "open_items": [{"title": f} for f in py_files[:15]],
        "closed_items": [],
        "in_progress_items": [],
        "blocked_items": [],
        "deployments": [],
    }


def build_report_md(facts: dict, period_label: str) -> str:
    c = facts["counts"]
    open_lines = (
        "\n".join(f"- {x.get('title')}" for x in facts["open_items"][:10])
        if facts["open_items"]
        else "нет данных"
    )
    closed_lines = (
        "\n".join(f"- {x.get('title')}" for x in facts["closed_items"][:10])
        if facts["closed_items"]
        else "нет данных"
    )
    blocked_lines = (
        "\n".join(f"- {x.get('title')}" for x in facts["blocked_items"][:10])
        if facts["blocked_items"]
        else "нет данных"
    )
    deploys_text = str(c["deployments"]) if c["deployments"] > 0 else "нет данных"

    return f"""# Статус-отчёт ({period_label}): {facts['repository']}
Сформировано: {facts['generated_at_utc']} | Источник: {facts['source']}

## Показатели
- Всего записей: {c['total']}
- Открытых: {c['open']}
- Закрытых: {c['closed']}
- В работе: {c['in_progress']}
- Заблокированных: {c['blocked']}

## Открытые элементы / файлы
{open_lines}

## Закрытые элементы
{closed_lines}

## Деплои
{deploys_text}

## Блокеры
{blocked_lines}

---
**Раскрытие использования ИИ:** локальный Ollama не использовался; сбор данных и расчёт счётчиков выполнены скриптом Python по источнику `{facts['source']}`, проверка фактов — человеком.
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--period", default="1", help="Номер/метка периода (например, 1 или 2)")
    args = parser.parse_args()

    try:
        facts = fetch_github_facts(REPO)
    except Exception as exc:
        facts = fetch_local_facts(Path("."))
        facts["fallback_reason"] = str(exc)

    facts_path = Path(f"facts_period_{args.period}.json")
    report_path = Path(f"report_period_{args.period}.md")

    facts_path.write_text(json.dumps(facts, ensure_ascii=False, indent=2), encoding="utf-8")
    report_md = build_report_md(facts, f"Период {args.period}")
    report_path.write_text(report_md, encoding="utf-8")

    print(report_md)
    print(f"Сохранено: {report_path} и {facts_path}")


if __name__ == "__main__":
    main()
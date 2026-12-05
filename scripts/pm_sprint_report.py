import json
import os
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def github_get(url: str, token: str | None = None):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "CafeFlow-PM-Bot",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(url, headers=headers)
    with urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_github_data(repo: str, token: str | None, days: int = 28):
    since_dt = datetime.now(timezone.utc) - timedelta(days=days)
    since_iso = since_dt.isoformat()

    commits = github_get(
        f"https://api.github.com/repos/{repo}/commits?since={since_iso}&per_page=100",
        token,
    )
    issues_raw = github_get(
        f"https://api.github.com/repos/{repo}/issues?state=all&per_page=100",
        token,
    )
    branches = github_get(
        f"https://api.github.com/repos/{repo}/branches?per_page=50",
        token,
    )

    # Исключаем Pull Request'ы из списка Issues для чистой оценки задач
    issues = [i for i in issues_raw if "pull_request" not in i]
    prs = [i for i in issues_raw if "pull_request" in i]

    stale_threshold = datetime.now(timezone.utc) - timedelta(days=7)
    risky_issues = []
    for item in issues:
        if item.get("state") == "open":
            updated_str = item.get("updated_at", "")
            try:
                updated_dt = datetime.fromisoformat(updated_str.replace("Z", "+00:00"))
                age_days = (datetime.now(timezone.utc) - updated_dt).days
            except ValueError:
                age_days = -1
            if age_days >= 7:
                risky_issues.append(
                    {
                        "number": item.get("number"),
                        "title": item.get("title"),
                        "age_days_since_update": age_days,
                        "labels": [l.get("name") for l in item.get("labels", [])],
                    }
                )

    compact_commits = [
        {
            "sha": c.get("sha", "")[:7],
            "date": c.get("commit", {}).get("author", {}).get("date", ""),
            "author": c.get("commit", {}).get("author", {}).get("name", ""),
            "message": c.get("commit", {}).get("message", "").splitlines()[0],
        }
        for c in commits
    ]

    compact_issues = [
        {
            "number": i.get("number"),
            "state": i.get("state"),
            "title": i.get("title"),
            "updated_at": i.get("updated_at"),
        }
        for i in issues
    ]

    return {
        "repo": repo,
        "period_days": days,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "commits_count": len(compact_commits),
        "commits": compact_commits,
        "issues_count": len(compact_issues),
        "issues": compact_issues,
        "prs_count": len(prs),
        "risky_open_issues": risky_issues,
        "branches": [b.get("name") for b in branches],
    }


def build_prompt(data: dict) -> str:
    prompt_template = """Ты — PM-ассистент проекта CafeFlow. Составь отчёт по итогам ДВУХ прошедших спринтов строго на основе переданных JSON-фактов.
Правила:
1. Не выдумывай статусы, даты, часы, имена исполнителей или выполненные задачи, которых нет в данных.
2. Если issues/PR или коммиты отсутствуют — напиши это явно.
3. Выдели: Сводку по 2 спринтам, Прогресс по коммитам/веткам, Рисковые/зависшие задачи (>= 7 дней без обновлений или блокеры), Следующие шаги.

Факты из репозитория:
"""
    return prompt_template + json.dumps(data, ensure_ascii=False, indent=2)


def generate_with_ollama(prompt: str, ollama_url: str, model: str) -> str | None:
    payload = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2},
        }
    ).encode("utf-8")
    req = Request(
        f"{ollama_url.rstrip('/')}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return body.get("response", "").strip()
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError):
        return None


def fallback_report(data: dict) -> str:
    lines = [
        f"# Отчёт за 2 спринта ({data['period_days']} дн.) — `{data['repo']}`",
        f"_Сформировано: {data['generated_at']}_",
        "",
        "## 1. Метрики активности (GitHub API)",
        f"- Коммитов за период: **{data['commits_count']}**",
        f"- Задач (Issues): **{data['issues_count']}**",
        f"- Pull Request'ов: **{data['prs_count']}**",
        f"- Ветки: `{', '.join(data['branches']) if data['branches'] else 'нет данных'}`",
        "",
        "## 2. Последние коммиты",
    ]
    if data["commits"]:
        for c in data["commits"][:15]:
            lines.append(f"- `{c['sha']}` ({c['date'][:10]}): {c['message']} — _{c['author']}_")
    else:
        lines.append("- Коммиты за указанный период не найдены.")

    lines.extend(["", "## 3. Рисковые / зависшие задачи (>= 7 дней без обновлений)"])
    if data["risky_open_issues"]:
        for r in data["risky_open_issues"]:
            lines.append(f"- #{r['number']} **{r['title']}** (без обновлений {r['age_days_since_update']} дн.)")
    else:
        lines.append("- Открытых задач с простоем >= 7 дней не зафиксировано (или Issues в репозитории не ведутся).")

    return "\n".join(lines)


def main():
    repo = os.getenv("GH_REPO", "AikunSharipqyzy/CafeFlow")
    token = os.getenv("GITHUB_TOKEN")
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b")
    days = int(os.getenv("SPRINT_DAYS", "28"))
    out_path = os.getenv("OUTPUT_PATH", "docs/pm/sprint_report_2sprints.md")

    data = collect_github_data(repo=repo, token=token, days=days)
    prompt = build_prompt(data)
    llm_text = generate_with_ollama(prompt=prompt, ollama_url=ollama_url, model=model)

    final_text = llm_text if llm_text else fallback_report(data)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(final_text + "\n")
    print(f"Saved report to {out_path}")


if __name__ == "__main__":
    main()

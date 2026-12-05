import json
import os
from datetime import datetime, timezone
from urllib.request import Request, urlopen

import matplotlib.pyplot as plt


def gh_get(url: str, token: str | None = None):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "CafeFlow-DORA-Dashboard",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(url, headers=headers)
    with urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def compute_dora(repo: str, token: str | None):
    commits = gh_get(f"https://api.github.com/repos/{repo}/commits?per_page=100", token)
    try:
        runs_data = gh_get(f"https://api.github.com/repos/{repo}/actions/runs?per_page=100", token)
        workflow_runs = runs_data.get("workflow_runs", [])
    except Exception:
        workflow_runs = []

    commit_times = []
    fix_commits = 0
    for c in commits:
        dt = parse_iso(c.get("commit", {}).get("author", {}).get("date"))
        if dt:
            commit_times.append(dt)
        msg = (c.get("commit", {}).get("message") or "").lower()
        if any(k in msg for k in ("fix", "hotfix", "revert", "bug")):
            fix_commits += 1

    commit_times.sort()
    span_days = 1.0
    if len(commit_times) >= 2:
        span_days = max((commit_times[-1] - commit_times[0]).total_seconds() / 86400.0, 1.0)

    success_runs = [r for r in workflow_runs if r.get("conclusion") == "success"]
    failed_runs = [r for r in workflow_runs if r.get("conclusion") in ("failure", "cancelled", "timed_out")]

    if workflow_runs:
        deploy_count = len(success_runs)
        total_runs = len(success_runs) + len(failed_runs)
        cfr_pct = (len(failed_runs) / total_runs * 100.0) if total_runs else 0.0
    else:
        deploy_count = len(commits)
        cfr_pct = (fix_commits / len(commits) * 100.0) if commits else 0.0

    deploy_freq_per_week = (deploy_count / span_days) * 7.0

    deltas_hours = []
    for i in range(1, len(commit_times)):
        diff_h = (commit_times[i] - commit_times[i - 1]).total_seconds() / 3600.0
        if diff_h >= 0:
            deltas_hours.append(diff_h)
    avg_lead_time_hours = (sum(deltas_hours) / len(deltas_hours)) if deltas_hours else 0.0

    mttr_samples = []
    ordered_runs = sorted(
        [r for r in workflow_runs if parse_iso(r.get("created_at"))],
        key=lambda x: parse_iso(x["created_at"]),
    )
    last_fail_dt = None
    for r in ordered_runs:
        dt = parse_iso(r["created_at"])
        conc = r.get("conclusion")
        if conc in ("failure", "cancelled", "timed_out") and last_fail_dt is None:
            last_fail_dt = dt
        elif conc == "success" and last_fail_dt is not None:
            mttr_samples.append((dt - last_fail_dt).total_seconds() / 3600.0)
            last_fail_dt = None

    mttr_hours = (sum(mttr_samples) / len(mttr_samples)) if mttr_samples else 0.0

    return {
        "repo": repo,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "commits_analyzed": len(commits),
        "span_days": round(span_days, 2),
        "deployment_frequency_per_week": round(deploy_freq_per_week, 2),
        "lead_time_hours": round(avg_lead_time_hours, 2),
        "change_failure_rate_pct": round(cfr_pct, 2),
        "mttr_hours": round(mttr_hours, 2),
    }


def render_chart(metrics: dict, out_png: str):
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    labels = [
        "Deploy Freq\n(/week)",
        "Lead Time\n(hours)",
        "Change Failure\nRate (%)",
        "MTTR\n(hours)",
    ]
    values = [
        metrics["deployment_frequency_per_week"],
        metrics["lead_time_hours"],
        metrics["change_failure_rate_pct"],
        metrics["mttr_hours"],
    ]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(labels, values, color=["#2563eb", "#0ea5e9", "#ef4444", "#10b981"])
    ax.set_title(f"DORA Metrics - {metrics['repo']} ({metrics['commits_analyzed']} commits)")
    ax.set_ylabel("Value")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{val}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    plt.tight_layout()
    plt.savefig(out_png, dpi=150)
    plt.close()


def main():
    repo = os.getenv("GH_REPO", "AikunSharipqyzy/CafeFlow")
    token = os.getenv("GITHUB_TOKEN")
    out_png = os.getenv("DORA_PNG", "docs/dora/dora_dashboard.png")
    out_md = os.getenv("DORA_MD", "docs/dora/dora_report.md")

    metrics = compute_dora(repo=repo, token=token)
    render_chart(metrics, out_png)

    os.makedirs(os.path.dirname(out_md), exist_ok=True)
    md_text = f"""# Дашборд метрик DORA - `{metrics['repo']}`

- **Сформировано:** `{metrics['generated_at']}`
- **Проанализировано коммитов:** `{metrics['commits_analyzed']}` (окно: `{metrics['span_days']}` дн.)

| Метрика DORA | Текущее значение | Текущий уровень | Комментарий по расчёту |
|---|---|---|---|
| **Deployment Frequency** | `{metrics['deployment_frequency_per_week']}` / нед. | Базовый (Low / начальный Medium) | По успешным CI/CD-запускам или коммитам в `main` |
| **Lead Time for Changes** | `{metrics['lead_time_hours']}` ч | Базовый (зависит от серии коммитов) | Средний интервал между последовательными коммитами |
| **Change Failure Rate** | `{metrics['change_failure_rate_pct']}` % | Базовый (требует автотестов) | Доля неуспешных прогонов CI/CD или исправлений |
| **MTTR** | `{metrics['mttr_hours']}` ч | Базовый (ручной разбор/откат) | Среднее время восстановления после сбоя CI/CD |

## Предлагаемые улучшения и ожидаемый эффект

1. **Автоматический CI/CD на каждый PR/коммит с кэшированием зависимостей (`pip` / Docker) и малыми инкрементальными PR:** повышает **Deployment Frequency** и сокращает **Lead Time for Changes** за счёт быстрой обратной связи и меньшего объёма изменений за раз.
2. **Обязательные проверки качества и безопасности (`ruff`, тесты/компиляция, `OSV-Scanner`) + защита ветки `main` и регламент отката:** снижают **Change Failure Rate** и сокращают **MTTR**, так как ошибки выявляются до слияния в `main`, а проблемные изменения быстро откатываются.

![DORA Dashboard](./dora_dashboard.png)
"""
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(md_text)

    print(f"Saved {out_png} and {out_md}")


if __name__ == "__main__":
    main()

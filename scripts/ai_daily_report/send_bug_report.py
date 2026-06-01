# -*- coding: utf-8 -*-
"""
Bug Report - Query Multica issues and send to Lark/Feishu.

Statistics cover Multica issues created in the last 7 days where:
  - label contains BUG
  - creator is one of zhoushichuan, lumeian, xiaomeishan
"""

import json
import os
import shutil
import subprocess
import sys
import time
import urllib3
import requests
from datetime import datetime, timedelta
from pathlib import Path
import pytz

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from config import (
    LARK_WEBHOOK_BUG_REPORT,
    TIMEZONE,
    REQUEST_TIMEOUT,
    VERIFY_SSL,
)


TESTERS = [
    {"account": "zhoushichuan", "name": "\u5468\u4e16\u4f20", "ordinal": "\u4e00", "emoji": "\U0001f535"},
    {"account": "xiaomeishan", "name": "\u8096\u73ab\u73ca", "ordinal": "\u4e8c", "emoji": "\U0001f7e3"},
    {"account": "lumeian", "name": "\u9646\u7f8e\u5b89", "ordinal": "\u4e09", "emoji": "\U0001f7e2"},
]

BUG_LABEL = "BUG"
DAYS_LOOKBACK = 7
DEFAULT_MULTICA_CLI = r"C:\Users\YY\.multica\bin\multica.exe"
MULTICA_CLI = os.environ.get("MULTICA_CLI", DEFAULT_MULTICA_CLI)
MULTICA_TOKEN_ENV = os.environ.get("MULTICA_TOKEN_ENV", "MULTICA_TOKEN")
MULTICA_PAGE_SIZE = int(os.environ.get("MULTICA_PAGE_SIZE", "100"))
MULTICA_MAX_PAGES = int(os.environ.get("MULTICA_MAX_PAGES", "100"))
MULTICA_PAGE_RETRIES = int(os.environ.get("MULTICA_PAGE_RETRIES", "3"))
MAX_ITEMS_PER_BUCKET = int(os.environ.get("BUG_REPORT_MAX_ITEMS_PER_BUCKET", "12"))
MULTICA_CLI_RETRIES = int(os.environ.get("MULTICA_CLI_RETRIES", "3"))

COUNTED_STATUSES = {"todo", "in_progress", "in_review"}
STATUS_ORDER = ["todo", "in_progress", "in_review"]
STATUS_TEXT = {
    "backlog": "\u5f85\u89c4\u5212",
    "todo": "\u5f85\u5904\u7406",
    "in_progress": "\u5904\u7406\u4e2d",
    "in_review": "\u5f85\u9a8c\u6536",
    "blocked": "\u963b\u585e",
    "done": "\u5df2\u5b8c\u6210",
    "cancelled": "\u5df2\u53d6\u6d88",
}


def log(msg):
    tz = pytz.timezone(TIMEZONE)
    ts = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    line = "[{}] {}".format(ts, msg)
    sys.stdout.buffer.write((line + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


def get_today():
    tz = pytz.timezone(TIMEZONE)
    return datetime.now(tz).strftime("%Y\u5e74%m\u6708%d\u65e5")


def get_date_range():
    tz = pytz.timezone(TIMEZONE)
    now = datetime.now(tz)
    since_dt = (now - timedelta(days=DAYS_LOOKBACK - 1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    today_str = now.strftime("%Y-%m-%d")
    since_str = since_dt.strftime("%Y-%m-%d")
    return since_dt, today_str, since_str


def _first_nonempty(data, keys):
    for key in keys:
        value = data.get(key)
        if value not in (None, ""):
            return value
    return None


def _string_values(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        values = []
        for key in ("account", "username", "name", "display_name", "email", "identifier", "slug"):
            item = value.get(key)
            if item:
                values.append(str(item))
        return values
    if isinstance(value, list):
        values = []
        for item in value:
            values.extend(_string_values(item))
        return values
    return [str(value)]


def _normalized(value):
    return str(value).strip().lower()


def parse_multica_date(date_str):
    if not date_str:
        return None

    text = str(date_str).strip()
    if not text:
        return None

    tz = pytz.timezone(TIMEZONE)
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"

    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        dt = None

    if dt is None:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                dt = datetime.strptime(text[:len(fmt)], fmt)
                break
            except ValueError:
                continue

    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = tz.localize(dt)
    return dt.astimezone(tz)


def issue_id(issue):
    return issue.get("identifier") or issue.get("number") or issue.get("key") or issue.get("id") or "unknown"


def issue_title(issue):
    return issue.get("title") or issue.get("name") or ""


def issue_labels(issue):
    labels = _first_nonempty(issue, ("labels", "label", "tags", "tag"))
    return _string_values(labels)


def issue_creator_values(issue):
    creator = _first_nonempty(
        issue,
        ("creator", "created_by", "createdBy", "author", "reporter", "opened_by", "openedBy", "user"),
    )
    values = _string_values(creator)
    for key in ("creator_name", "creator_account", "created_by_name", "author_name", "reporter_name"):
        if issue.get(key):
            values.append(str(issue[key]))
    return values


def issue_creator_ids(issue):
    values = []
    for key in ("creator_id", "created_by_id", "author_id", "reporter_id", "opened_by_id"):
        if issue.get(key):
            values.append(str(issue[key]))
    creator = _first_nonempty(issue, ("creator", "created_by", "createdBy", "author", "reporter"))
    if isinstance(creator, dict):
        for key in ("id", "user_id", "member_id"):
            if creator.get(key):
                values.append(str(creator[key]))
    return values


def issue_created_at(issue):
    return _first_nonempty(issue, ("created_at", "createdAt", "created", "created_time", "openedDate", "opened_at"))


def issue_project_name(issue):
    project = _first_nonempty(issue, ("project", "project_name", "projectName"))
    values = _string_values(project)
    return values[0] if values else "\u672a\u5206\u7ec4"


def issue_project_id(issue):
    return issue.get("project_id") or issue.get("projectId")


def issue_project_group(issue, project_map=None):
    project = _first_nonempty(issue, ("project", "project_name", "projectName"))
    if isinstance(project, dict):
        for key in ("key", "identifier", "title", "name"):
            if project.get(key):
                return str(project[key])

    project_id = issue_project_id(issue)
    if project_id and project_map:
        return project_map.get(str(project_id), "\u672a\u5206\u7ec4")

    return issue_project_name(issue)


def has_bug_label(issue):
    wanted = _normalized(BUG_LABEL)
    return any(_normalized(label) == wanted for label in issue_labels(issue))


def creator_account(issue, member_map=None):
    accounts = {_normalized(t["account"]) for t in TESTERS}
    values = issue_creator_values(issue)
    if member_map:
        for creator_id in issue_creator_ids(issue):
            values.extend(member_map.get(creator_id, []))

    for value in values:
        normalized = _normalized(value)
        local_part = normalized.split("@", 1)[0]
        if normalized in accounts:
            return normalized
        if local_part in accounts:
            return local_part
    return ""


def resolve_multica_cli():
    if os.path.isfile(MULTICA_CLI):
        return MULTICA_CLI
    found = shutil.which(MULTICA_CLI)
    if found:
        return found
    raise FileNotFoundError(
        "multica CLI not found. Expected at {}, or set MULTICA_CLI.".format(MULTICA_CLI)
    )


def read_windows_env_var(name):
    if os.name != "nt":
        return None
    try:
        import winreg
    except ImportError:
        return None

    locations = [
        (winreg.HKEY_CURRENT_USER, "Environment"),
        (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
    ]
    for root, path in locations:
        try:
            with winreg.OpenKey(root, path) as key:
                value, _ = winreg.QueryValueEx(key, name)
                if value:
                    return str(value)
        except OSError:
            continue
    return None


def get_auth_token():
    return os.environ.get(MULTICA_TOKEN_ENV) or read_windows_env_var(MULTICA_TOKEN_ENV)


def multica_env():
    env = os.environ.copy()
    token = get_auth_token()
    if token:
        env["MULTICA_TOKEN"] = token
    return env


def run_multica_json(args, description):
    cmd = [resolve_multica_cli()] + args
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=REQUEST_TIMEOUT,
        env=multica_env(),
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "{} failed (exit {}): {}".format(
                description,
                proc.returncode, proc.stderr.strip() or proc.stdout.strip()
            )
        )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("{} returned non-JSON output: {}".format(description, exc))


def run_multica_json_with_retry(args, description):
    for attempt in range(1, MULTICA_CLI_RETRIES + 1):
        try:
            return run_multica_json(args, description)
        except Exception:
            if attempt >= MULTICA_CLI_RETRIES:
                raise
            time.sleep(2 * attempt)


def run_multica_issue_list(limit, offset):
    return run_multica_json_with_retry(
        [
            "issue",
            "list",
            "--output",
            "json",
            "--limit",
            str(limit),
            "--offset",
            str(offset),
        ],
        "multica issue list",
    )


def run_multica_workspace_members():
    members = run_multica_json_with_retry(
        ["workspace", "members", "--output", "json"],
        "multica workspace members",
    )
    if not isinstance(members, list):
        raise RuntimeError("Unexpected multica workspace members JSON shape: {}".format(type(members).__name__))
    return members


def _build_actor_map(actors):
    actor_map = {}
    for actor in actors:
        if not isinstance(actor, dict):
            continue
        values = []
        for key in ("name", "email", "display_name", "account"):
            if actor.get(key):
                values.append(str(actor[key]))
        for key in ("id", "user_id"):
            if actor.get(key):
                actor_map[str(actor[key])] = values[:]
    return actor_map


def build_member_map(members):
    return _build_actor_map(members)


def run_multica_agent_list():
    agents = run_multica_json_with_retry(
        ["agent", "list", "--output", "json"],
        "multica agent list",
    )
    if not isinstance(agents, list):
        raise RuntimeError("Unexpected multica agent list JSON shape: {}".format(type(agents).__name__))
    return agents


def build_agent_map(agents):
    return _build_actor_map(agents)


def run_multica_project_list():
    projects = run_multica_json_with_retry(
        ["project", "list", "--output", "json"],
        "multica project list",
    )
    if not isinstance(projects, list):
        raise RuntimeError("Unexpected multica project list JSON shape: {}".format(type(projects).__name__))
    return projects


def build_project_map(projects):
    project_map = {}
    for project in projects:
        if not isinstance(project, dict) or not project.get("id"):
            continue
        name = (
            project.get("key")
            or project.get("identifier")
            or project.get("title")
            or project.get("name")
            or str(project["id"])
        )
        project_map[str(project["id"])] = str(name)
    return project_map


def fetch_all_multica_issues():
    all_issues = []
    offset = 0

    for _ in range(MULTICA_MAX_PAGES):
        data = None
        for attempt in range(1, MULTICA_PAGE_RETRIES + 1):
            try:
                data = run_multica_issue_list(MULTICA_PAGE_SIZE, offset)
                break
            except Exception:
                if attempt >= MULTICA_PAGE_RETRIES:
                    raise
                time.sleep(2 * attempt)

        issues = data.get("issues", data if isinstance(data, list) else [])
        if not isinstance(issues, list):
            raise RuntimeError("Unexpected multica issue list JSON shape: {}".format(type(issues).__name__))

        all_issues.extend(issues)
        total = data.get("total") if isinstance(data, dict) else None
        has_more = data.get("has_more") if isinstance(data, dict) else None

        if has_more is False:
            break
        if total is not None and len(all_issues) >= int(total):
            break
        if len(issues) < MULTICA_PAGE_SIZE:
            break

        offset += MULTICA_PAGE_SIZE

    return all_issues


def aggregate_by_tester(all_issues, since_dt, member_map=None, project_map=None):
    result = {
        t["account"]: {
            "by_group": {},
            "total_counted": 0,
            "status_counts": {},
        }
        for t in TESTERS
    }

    for issue in all_issues:
        if not isinstance(issue, dict) or not has_bug_label(issue):
            continue

        account = creator_account(issue, member_map)
        if account not in result:
            continue

        created_at = parse_multica_date(issue_created_at(issue))
        if created_at is None or created_at < since_dt:
            continue

        status = _normalized(issue.get("status") or "unknown")
        if status not in COUNTED_STATUSES:
            continue

        group = issue_project_group(issue, project_map)
        bucket = result[account]["by_group"].setdefault(
            group,
            {"by_status": {}},
        )
        item = {
            "id": issue_id(issue),
            "title": issue_title(issue),
            "status": status,
            "created_at": created_at.strftime("%m-%d"),
        }

        bucket["by_status"].setdefault(status, []).append(item)

        status_counts = result[account]["status_counts"]
        status_counts[status] = status_counts.get(status, 0) + 1
        result[account]["total_counted"] += 1

    return result


def total_count(stats):
    return stats.get("total_counted", 0)


def pct(part, whole):
    if whole <= 0:
        return "0%"
    return "{:.0f}%".format(part * 100.0 / whole)


def item_line(item):
    title = issue_title({"title": item.get("title", "")})
    if len(title) > 42:
        title = title[:39] + "..."
    return "- {} {}".format(item["id"], title or "\u65e0\u6807\u9898")


def item_list(items):
    if not items:
        return "\u6682\u65e0"
    sorted_items = sorted(items, key=lambda x: str(x["id"]))
    shown = sorted_items[:MAX_ITEMS_PER_BUCKET]
    lines = [item_line(item) for item in shown]
    if len(sorted_items) > MAX_ITEMS_PER_BUCKET:
        lines.append("- ... \u8fd8\u6709 {} \u4e2a".format(len(sorted_items) - MAX_ITEMS_PER_BUCKET))
    return "\n".join(lines)


def status_summary(status_counts):
    if not status_counts:
        return "\u65e0"
    parts = []
    for status in sorted(status_counts.keys()):
        parts.append("{} {}".format(STATUS_TEXT.get(status, status), status_counts[status]))
    return " / ".join(parts)


def sorted_statuses(by_status):
    known = [status for status in STATUS_ORDER if by_status.get(status)]
    unknown = sorted(status for status in by_status.keys() if status not in STATUS_ORDER and by_status.get(status))
    return known + unknown


def status_sections(group_data):
    by_status = group_data.get("by_status", {})
    sections = []
    for status in sorted_statuses(by_status):
        items = by_status[status]
        sections.append(
            "**{}（{}）**\n{}".format(
                STATUS_TEXT.get(status, status),
                len(items),
                item_list(items),
            )
        )
    return "\n\n".join(sections) if sections else "\u6682\u65e0"


def tester_block(ordinal, name, account, stats, emoji="\U0001f464", is_last=False):
    person_total = total_count(stats)
    by_group = stats.get("by_group", {})

    header = (
        "---\n"
        "{emoji} **{ordinal}\u3001{name}\uff08{account}\uff09**\n"
        "\u5408\u8ba1\uff1a**{total}** | \u7edf\u8ba1\u72b6\u6001\uff1aTodo / In Progress / In Review\n"
        "\u72b6\u6001\u5206\u5e03\uff1a{status_summary}\n"
    ).format(
        emoji=emoji,
        ordinal=ordinal,
        name=name,
        account=account,
        total=person_total,
        status_summary=status_summary(stats.get("status_counts", {})),
    )

    if person_total == 0:
        body = "\u672c\u5468\u671f\u6682\u65e0 BUG issue"
    else:
        blocks = []
        for group in sorted(by_group.keys()):
            group_data = by_group[group]
            block = [
                "**\u9879\u76ee\uff1a{}**".format(group),
                status_sections(group_data),
            ]
            blocks.append("\n".join(block))
        body = "\n\n".join(blocks)

    text = header + body
    if is_last:
        text += (
            "\n---\n"
            "*\u6570\u636e\u6765\u6e90\uff1aMultica Issues"
            " | \u7b5b\u9009\u6761\u4ef6\uff1aLabel=BUG\uff0c\u521b\u5efa\u4eba=zhoushichuan/lumeian/xiaomeishan"
            " | \u6bcf\u5468\u4e00\u4e09\u4e94 10:00 \u66f4\u65b0\uff08\u8fd17\u5929\u6570\u636e\uff09*"
        )
    return text


def build_lark_payload(today, since_str, today_plain, aggregated):
    tester_names = " / ".join(t["name"] for t in TESTERS)
    total_all = sum(total_count(v) for v in aggregated.values())
    status_totals = {}
    for stats in aggregated.values():
        for status, count in stats.get("status_counts", {}).items():
            status_totals[status] = status_totals.get(status, 0) + count

    elem0 = (
        "\U0001f4c5 **{today}**\n"
        "---\n"
        "\U0001f41b **BUG \u7edf\u8ba1\u65e5\u62a5\uff08Multica\uff09**\n"
        "\u7edf\u8ba1\u5468\u671f\uff1a{since} \u81f3 {today_plain}\n"
        "\u7b5b\u9009\u6761\u4ef6\uff1aLabel=BUG\uff1b\u521b\u5efa\u4eba={accounts}\n"
        "\u7edf\u8ba1\u72b6\u6001\uff1aTodo / In Progress / In Review\uff08\u4e0d\u7edf\u8ba1\u5176\u4ed6\u72b6\u6001\uff09\n"
        "\u7edf\u8ba1\u4eba\u5458\uff1a{names}\n"
        "\u603b BUG\uff1a**{total_all}** | \u72b6\u6001\u5206\u5e03\uff1a{status_summary}"
    ).format(
        today=today,
        since=since_str,
        today_plain=today_plain,
        accounts=", ".join(t["account"] for t in TESTERS),
        names=tester_names,
        total_all=total_all,
        status_summary=status_summary(status_totals),
    )

    elements = [{"tag": "markdown", "content": elem0}]
    for i, tester in enumerate(TESTERS):
        account = tester["account"]
        stats = aggregated.get(
            account,
            {"by_group": {}, "total_counted": 0, "status_counts": {}},
        )
        elements.append(
            {
                "tag": "markdown",
                "content": tester_block(
                    tester["ordinal"],
                    tester["name"],
                    account,
                    stats,
                    emoji=tester.get("emoji", "\U0001f464"),
                    is_last=(i == len(TESTERS) - 1),
                ),
            }
        )

    return {
        "msg_type": "interactive",
        "card": {
            "config": {"wide_screen_mode": True},
            "header": {
                "template": "blue",
                "title": {
                    "content": "BUG\u7edf\u8ba1\u65e5\u62a5 - {}".format(today),
                    "tag": "plain_text",
                },
            },
            "elements": elements,
        },
    }


def send_to_lark(payload):
    resp = requests.post(
        LARK_WEBHOOK_BUG_REPORT,
        headers={"Content-Type": "application/json"},
        json=payload,
        timeout=30,
        verify=VERIFY_SSL,
    )
    resp.raise_for_status()
    return resp.json()


_LOCK_FILE = Path(__file__).parent / ".last_bug_report_date"


def _today_str():
    return datetime.now(pytz.timezone(TIMEZONE)).strftime("%Y-%m-%d")


def _env_flag(name):
    return _normalized(os.environ.get(name, "")) in {"1", "true", "yes", "on"}


def is_already_sent():
    if _env_flag("BUG_REPORT_FORCE_SEND"):
        log("[INFO] BUG_REPORT_FORCE_SEND is enabled, ignoring today's send lock.")
        return False
    if _LOCK_FILE.exists():
        last = _LOCK_FILE.read_text(encoding="utf-8").strip()
        if last == _today_str():
            log("[SKIP] {} already sent today, skipping.".format(last))
            return True
    return False


def mark_sent():
    _LOCK_FILE.write_text(_today_str(), encoding="utf-8")


MAX_RETRIES = 5
RETRY_DELAYS = [60, 180, 300, 600]


def main():
    if is_already_sent():
        sys.exit(0)

    log("=" * 50)
    log("  Bug Report - Multica Issues (Last {} Days)".format(DAYS_LOOKBACK))
    log("=" * 50)

    since_dt, today_plain, since_plain = get_date_range()
    today = get_today()
    log("[1/4] Date range: {} ~ {}".format(since_plain, today_plain))
    log("[INFO] Multica CLI: {}".format(MULTICA_CLI))
    log("[INFO] Auth token env: {} ({})".format(MULTICA_TOKEN_ENV, "set" if get_auth_token() else "not set"))

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            if attempt > 1:
                log("[RETRY] Attempt {}/{}".format(attempt, MAX_RETRIES))

            log("[2/4] Fetching issue data from Multica CLI...")
            members = run_multica_workspace_members()
            member_map = build_member_map(members)
            log("      Workspace members fetched: {}".format(len(members)))
            agents = run_multica_agent_list()
            agent_map = build_agent_map(agents)
            creator_map = {}
            creator_map.update(member_map)
            creator_map.update(agent_map)
            log("      Agents fetched: {}".format(len(agents)))
            projects = run_multica_project_list()
            project_map = build_project_map(projects)
            log("      Projects fetched: {}".format(len(projects)))
            all_issues = fetch_all_multica_issues()
            log("      Total issues fetched: {}".format(len(all_issues)))

            log("[3/4] Filtering Label=BUG and aggregating by creator...")
            aggregated = aggregate_by_tester(all_issues, since_dt, creator_map, project_map)
            for tester in TESTERS:
                account = tester["account"]
                stats = aggregated[account]
                log(
                    "      {}({}): total={}, todo={}, in_progress={}, in_review={}, groups={}".format(
                        tester["name"],
                        account,
                        total_count(stats),
                        stats.get("status_counts", {}).get("todo", 0),
                        stats.get("status_counts", {}).get("in_progress", 0),
                        stats.get("status_counts", {}).get("in_review", 0),
                        len(stats["by_group"]),
                    )
                )

            log("[4/4] Sending to Lark...")
            payload = build_lark_payload(today, since_plain, today_plain, aggregated)
            result = send_to_lark(payload)

            if result.get("code") == 0:
                log("      SUCCESS - {} Bug report sent [OK]".format(today))
                mark_sent()
                log("=" * 50)
                return
            raise RuntimeError("Lark error: {}".format(result))

        except Exception as e:
            log("[ERROR] Attempt {}/{} failed: {}".format(attempt, MAX_RETRIES, e))
            if attempt < MAX_RETRIES:
                delay = RETRY_DELAYS[min(attempt - 1, len(RETRY_DELAYS) - 1)]
                log("      Waiting {}s before retry...".format(delay))
                time.sleep(delay)

    log("[FATAL] All {} attempts failed, giving up.".format(MAX_RETRIES))
    sys.exit(1)


if __name__ == "__main__":
    main()

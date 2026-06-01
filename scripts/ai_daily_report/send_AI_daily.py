# -*- coding: utf-8 -*-
"""
AI 测试日报 - 自动生成并发送到飞书
架构：Tavily 搜索原始新闻 → DeepSeek 总结格式化 → 发送飞书卡片
"""
import json
import sys
import time
import urllib3
import requests
from datetime import datetime
from pathlib import Path
import pytz
import httpx
from openai import OpenAI

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
    TAVILY_API_KEY,
    LARK_WEBHOOK_AI_REPORT,
    TIMEZONE,
    REQUEST_TIMEOUT,
    TAVILY_MAX_RESULTS,
    VERIFY_SSL,
)

# ── 4个搜索方向的查询词（聚焦对测试团队有用的信号） ────────────────
SEARCH_QUERIES = {
    "s1": "latest open source AI testing tools QA automation test generation framework release update",
    "s2": "AI software testing quality assurance case study test strategy LLM agents",
    "s3": "latest AI model release developer platform enterprise AI regulation security",
    "s5": "software engineering testing AI fundamentals concepts LLM evaluation agents developer knowledge",
}

# ── DeepSeek 格式化提示词 ────────────────────────────────────
FORMAT_PROMPT = """你是测试团队的 AI 情报分析员，服务对象是 QA、测试开发、测试经理。
我会给你 4 个方向的最新 AI 新闻/文章搜索结果。请不要做泛泛的新闻搬运，而是筛选对测试团队有判断价值或行动价值的信息。

任务：
1. 每个板块最多选 3 条，只保留高价值、可信、最近的信息；低价值营销稿、重复转载、缺少明确来源的信息要剔除。
2. 每条必须包含：发生了什么、为什么值得测试团队关注、建议如何跟进。
3. 如果某个板块没有足够高价值内容，不要硬凑，写“暂无高价值更新”，并简单说明原因。
4. 严格按照以下 JSON 格式返回，不要包含任何额外说明或代码块标记。

返回格式：
{{
  "s1": "🛠️ **一、开源AI测试工具与平台**\\n\\n1. **工具/平台名**（日期，来源）\\n   - 动态：一句话说明开源工具、平台或框架的更新内容\\n   - 价值：说明它可能改善/影响哪类测试工作，或可替代/补充现有哪类工具链\\n   - 建议：给测试团队一个具体跟进行动，例如调研、试用、接入 PoC 或暂不跟进",
  "s2": "🔬 **二、AI测试方法与实践**\\n\\n1. **方法/案例名**（日期，来源）\\n   - 动态：一句话说明案例或方法\\n   - 价值：说明可借鉴点或风险\\n   - 建议：给出可试点的场景",
  "s3": "🔥 **三、AI重大新闻**\\n\\n1. **事件主体**（日期，来源）\\n   - 动态：一句话说明事件\\n   - 影响：说明对研发、测试、合规或成本的潜在影响\\n   - 关注：说明后续需要观察什么",
  "s5": "💡 **四、研发/测试需了解的基础知识与概念**\\n\\n1. **知识点/概念名**（日期，来源）\\n   - 概念：用一句话解释它是什么，避免堆术语\\n   - 价值：说明研发/测试为什么需要理解它，关联到具体工作场景\\n   - 建议：说明适合谁学习、如何在团队内消化或验证",
  "footer": "*数据来源：列出本次实际采用的来源网站名，最多 6 个 | 由 AI 自动筛选整理*"
}}

筛选原则：
- 板块一优先选择开源 AI 测试工具、开源自动化测试平台、开源测试生成/执行/分析框架；如果不是开源内容，除非对测试团队价值很高，否则不要放入板块一。
- 板块二必须与软件测试、QA、测试开发、质量工程直接相关。
- 板块三不限于测试，但必须能说明对研发/测试团队的间接影响，不能只写融资、流量、八卦。
- 板块四优先选择研发、测试、AI 相关的基础知识、关键概念、常见方法或判断框架，例如 LLM evaluation、AI agent、RAG、prompt engineering、代码智能体、自动化验证、质量度量、软件工程 AI 等。
- 板块四要写成“帮助团队补齐认知”的内容：解释清楚概念、说明和研发/测试工作的关系，并给出适合测试团队的学习或落地建议。
- 每条控制在 3 个短 bullet 内，避免空话，例如“提升效率”“值得关注”必须说明具体提升什么、谁该关注。
- 只基于搜索结果给出的标题、摘要、日期、来源判断；不要编造搜索结果中不存在的事实。
- 所有内容必须是中文，关键词用 **粗体**，不使用中文弯引号。

以下是各方向的搜索结果：
{search_results}
"""


# ── 工具函数 ─────────────────────────────────────────────────

def get_today() -> str:
    """获取 Asia/Shanghai 时区当前日期"""
    tz = pytz.timezone(TIMEZONE)
    return datetime.now(tz).strftime("%Y年%m月%d日")


TAVILY_TIMEOUT = (10, REQUEST_TIMEOUT)   # (connect_timeout, read_timeout)


def tavily_search(query: str, topic_name: str) -> str:
    """调用 Tavily API 搜索单个方向，返回格式化的文本结果"""
    resp = requests.post(
        "https://api.tavily.com/search",
        headers={
            "Authorization": f"Bearer {TAVILY_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "query": query,
            "topic": "news",
            "days": 7,
            "max_results": TAVILY_MAX_RESULTS,
            "include_answer": False,
            "include_raw_content": False,
        },
        timeout=TAVILY_TIMEOUT,
        verify=VERIFY_SSL,
    )
    resp.raise_for_status()
    data = resp.json()

    results = data.get("results", [])
    if not results:
        return f"[{topic_name}] 暂无相关搜索结果"

    lines = [f"=== {topic_name} ==="]
    for i, r in enumerate(results, 1):
        title = r.get("title", "无标题")
        content = r.get("content", "")[:500].replace("\n", " ")
        url = r.get("url", "")
        published = r.get("published_date", "")
        lines.append(f"{i}. [{title}] ({published})\n   {content}\n   来源: {url}")

    return "\n".join(lines)


def search_all_topics() -> str:
    """搜索4个方向，返回拼接的原始结果"""
    topics = {
        "s1": "开源AI测试工具与平台",
        "s2": "AI测试方法与实践",
        "s3": "AI重大新闻",
        "s5": "研发/测试需了解的基础知识与概念",
    }

    all_results = []
    for key, (query, name) in zip(
        SEARCH_QUERIES.keys(),
        [(v, topics[k]) for k, v in SEARCH_QUERIES.items()],
    ):
        log(f"  Searching: {name}...")
        try:
            result = tavily_search(query, name)
            all_results.append(result)
        except Exception as e:
            all_results.append(f"=== {name} ===\n[搜索失败: {e}]")

    return "\n\n".join(all_results)


def deepseek_format(raw_results: str) -> dict:
    """调用 DeepSeek 将原始搜索结果总结格式化为4个板块，返回 sections 字典"""
    client = OpenAI(
        api_key=
        base_url=DEEPSEEK_BASE_URL,
        http_client=httpx.Client(verify=VERIFY_SSL),
    )

    prompt = FORMAT_PROMPT.format(search_results=raw_results)

    response = client.chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=[
            {
                "role": "system",
                "content": "你是面向测试团队的AI情报分析员。请严格按照用户要求的JSON格式返回，不要添加任何额外文字。",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=4500,
    )

    raw = response.choices[0].message.content.strip()

    # 清理可能的 markdown 代码块包装
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1] if len(parts) >= 2 else raw
        if raw.lower().startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    sections = json.loads(raw)

    missing = {"s1", "s2", "s3", "s5", "footer"} - set(sections.keys())
    if missing:
        raise ValueError(f"DeepSeek 返回的 JSON 缺少字段：{missing}")

    return sections


def build_lark_payload(today: str, sections: dict) -> dict:
    """组装飞书 Interactive Card payload"""
    s1_with_date = f"📅 **{today}**\n\n" + sections["s1"]

    def hr():
        return {"tag": "hr"}

    def md(content):
        return {"tag": "markdown", "content": content}

    return {
        "msg_type": "interactive",
        "card": {
            "config": {"wide_screen_mode": True},
            "elements": [
                md(s1_with_date),
                hr(),
                md(sections["s2"]),
                hr(),
                md(sections["s3"]),
                hr(),
                md(sections["s5"]),
                hr(),
                md(sections["footer"]),
            ],
            "header": {
                "template": "blue",
                "title": {
                    "content": f"AI 测试日报 - {today}",
                    "tag": "plain_text",
                },
            },
        },
    }


def send_to_lark(payload: dict) -> dict:
    """发送 payload 到飞书 Webhook"""
    resp = requests.post(
        LARK_WEBHOOK_AI_REPORT,
        headers={"Content-Type": "application/json"},
        json=payload,
        timeout=30,
        verify=VERIFY_SSL,
    )
    resp.raise_for_status()
    return resp.json()


# ── 主流程 ───────────────────────────────────────────────────

def log(msg: str):
    """带时间戳的日志输出，强制使用 UTF-8 写入 stdout"""
    tz = pytz.timezone(TIMEZONE)
    ts = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    sys.stdout.buffer.write((line + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


_LOCK_FILE = Path(__file__).parent / ".last_run_date"
_PAUSE_FILE = Path(__file__).parent / ".paused"

MAX_RETRIES = 3
RETRY_DELAY = 30   # seconds


def _today_date_str() -> str:
    return datetime.now(pytz.timezone(TIMEZONE)).strftime("%Y-%m-%d")


def is_already_sent() -> bool:
    if _LOCK_FILE.exists():
        last = _LOCK_FILE.read_text(encoding="utf-8").strip()
        if last == _today_date_str():
            log(f"[SKIP] 今日 {last} 已发送过 AI Daily Report，跳过本次执行。")
            return True
    return False


def mark_sent():
    _LOCK_FILE.write_text(_today_date_str(), encoding="utf-8")


def main():
    if _PAUSE_FILE.exists():
        log("[PAUSED] AI Daily Report 已暂停，如需恢复请删除 .paused 文件。")
        sys.exit(0)

    if is_already_sent():
        sys.exit(0)

    log("=" * 43)
    log("  AI Daily Report - Auto Send")
    log("=" * 43)

    today = get_today()
    log(f"[1/4] Date: {today}")

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            if attempt > 1:
                log(f"[RETRY] Attempt {attempt}/{MAX_RETRIES}")

            log("[2/4] Searching AI news via Tavily...")
            raw_results = search_all_topics()
            log("      Search completed")

            log("[3/4] Formatting via DeepSeek...")
            sections = deepseek_format(raw_results)
            log("      Content generated")

            log("[4/4] Sending to Lark...")
            payload = build_lark_payload(today, sections)
            result = send_to_lark(payload)

            if result.get("code") == 0:
                log(f"      SUCCESS - {today} AI Daily Report sent [OK]")
                mark_sent()
                log("=" * 43)
                return
            else:
                raise RuntimeError(f"Lark error: {result}")

        except Exception as e:
            log(f"[ERROR] Attempt {attempt}/{MAX_RETRIES} failed: {e}")
            if attempt < MAX_RETRIES:
                log(f"      Waiting {RETRY_DELAY}s before retry...")
                time.sleep(RETRY_DELAY)

    log(f"[FATAL] All {MAX_RETRIES} attempts failed, giving up.")
    sys.exit(1)


if __name__ == "__main__":
    main()

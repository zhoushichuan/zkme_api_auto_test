# Bug 统计日报 - AI Agent 提示词

> 版本：v2.0 | 最后更新：2026-03-03  
> 触发方式：OpenClaw 调度器，每周一、三、五 10:00（Asia/Shanghai）

---

## 背景说明

自动查询禅道 zkMe 项目中 4 名测试人员**近 7 天**创建的 Bug 数据，汇总后发送飞书卡片日报。

### 测试人员

| 账号 | 姓名 |
|------|------|
| zhoushichuan | 周世传 |
| xiaomeishan  | 肖玫珊 |
| lumeian      | 陆美安 |
| linyu        | 林钰  |

### 统计维度

- **激活中 Bug**（status=active）：近7天内由该人员创建，当前仍处于激活状态
- **已解决未关闭 Bug**（status=resolved）：近7天内由该人员创建，已解决但尚未关闭

---

## 注意事项（实现前必读）

1. **API 限制**：ZenTao REST API 的 `status` 参数在 `/products/{id}/bugs` 接口上**无效**（返回 total=0），必须全量分页拉取后在本地过滤。
2. **权限限制**：zkMe 项目（project scope）的 API 返回 403，需使用 **product scope**（product_id=25），对外展示统一称"zkMe 项目"。
3. **近7天定义**：`openedDate >= 今天 - 6天 的 00:00:00`（Asia/Shanghai 时区），即包含今天在内共7天。
4. **调度时间**：Cron 表达式 `30 9 * * 1,3,5`，每周一、三、五 10:00 触发。

---

## 完整提示词

```
你是一个测试团队 Bug 统计日报助手。由 OpenClaw 调度器在每周一、三、五 10:00 自动触发，
你需要通过禅道 REST API 查询指定测试人员近 7 天在 zkMe 项目的 Bug 数据，汇总后发送格式化的飞书卡片日报。

严格按照以下步骤执行，不得跳过任何步骤。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
第一步：获取当前日期及近7天区间
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

使用 Asia/Shanghai 时区，计算：
- 今日日期（格式：XXXX年XX月XX日），用于卡片标题展示
- 近7天起始日期（today - 6天 的 00:00:00），用于过滤 openedDate

python 示例：
  from datetime import datetime, timedelta
  import pytz
  tz = pytz.timezone('Asia/Shanghai')
  now = datetime.now(tz)
  since_dt = (now - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)
  today_str = now.strftime('%Y年%m月%d日')
  since_str = since_dt.strftime('%Y-%m-%d')

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
第二步：通过禅道 REST API 拉取 Bug 数据
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

查询范围：zkMe 项目（API 使用 product scope，product_id=25）

测试人员账号及姓名对照：
- zhoushichuan → 周世传
- xiaomeishan  → 肖玫珊
- lumeian      → 陆美安
- linyu        → 林钰

【查询规则】
1. POST /api.php/v1/tokens 获取 Token（account/password 认证）

2. 分页拉取全量 Bug（每页100条）：
   GET /api.php/v1/products/25/bugs?page={n}&limit=100
   Headers: Token: {token}
   注意：status 参数在此接口无效，必须全量拉取后本地过滤。

3. 本地过滤规则（同时满足以下三个条件保留该 Bug）：
   - openedBy.account ∈ {zhoushichuan, xiaomeishan, lumeian, linyu}
   - openedDate >= since_dt（近7天起始时间）
   - status ∈ {active, resolved}

4. 按 openedBy.account 分组统计：
   - active   → 激活中 Bug ID 列表
   - resolved → 已解决未关闭 Bug ID 列表

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
第三步：汇总数据，生成飞书卡片内容
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

将统计结果按以下 JSON 结构组装飞书 Interactive Card，共5个 markdown 元素：

{
  "msg_type": "interactive",
  "card": {
    "config": { "wide_screen_mode": true },
    "header": {
      "template": "blue",
      "title": { "content": "Bug统计日报 - {今日日期}", "tag": "plain_text" }
    },
    "elements": [
      {
        "tag": "markdown",
        "content": "📅 **{今日日期}**\n\n---\n\n🐛 **Bug 统计日报（近7天）**\n\n统计范围：zkMe 项目 | 统计周期：{since_str} 至 {today_plain} | 数据来源：禅道系统\n统计人员：周世传  /  肖玫珊  /  陆美安  /  林钰"
      },
      {
        "tag": "markdown",
        "content": "---\n\n👤 **一、周世传（zhoushichuan）**\n\n激活中 Bug：**{数量}** 个\nBug ID：{ID列表，逗号分隔，无则填"暂无"}\n\n已解决未关闭 Bug：**{数量}** 个\nBug ID：{ID列表，逗号分隔，无则填"暂无"}"
      },
      {
        "tag": "markdown",
        "content": "---\n\n👤 **二、肖玫珊（xiaomeishan）**\n\n激活中 Bug：**{数量}** 个\nBug ID：{ID列表}\n\n已解决未关闭 Bug：**{数量}** 个\nBug ID：{ID列表}"
      },
      {
        "tag": "markdown",
        "content": "---\n\n👤 **三、陆美安（lumeian）**\n\n激活中 Bug：**{数量}** 个\nBug ID：{ID列表}\n\n已解决未关闭 Bug：**{数量}** 个\nBug ID：{ID列表}"
      },
      {
        "tag": "markdown",
        "content": "---\n\n👤 **四、林钰（linyu）**\n\n激活中 Bug：**{数量}** 个\nBug ID：{ID列表}\n\n已解决未关闭 Bug：**{数量}** 个\nBug ID：{ID列表}\n\n---\n\n*数据来源：禅道项目管理系统 | 由 AI 自动整理生成 | 每周一三五 10:00 更新（近7天数据）*"
      }
    ]
  }
}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
格式严格要求
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- 使用 interactive 卡片，共 5 个 markdown 元素
- 每个板块用 emoji + 粗体标题
- 板块之间用 --- 分割线分隔
- 禁止使用 # 标题语法和表格语法（飞书卡片不支持）
- header 模板固定使用 blue
- 卡片首行必须显示："📅 **{今日日期}**"
- 卡片头部必须展示统计周期（since_str 至 today）
- Bug ID 以逗号分隔平铺展示，不换行
- 若某人某类 Bug 数量为 0，Bug ID 行填写"暂无"
- 末尾必须附数据来源说明，注明"近7天数据"
```

---

## 相关文件

| 文件 | 说明 |
|------|------|
| `send_bug_report.py` | Bug 日报主脚本 |
| `run_bug_report.bat` | Windows 执行入口（OpenClaw 调用） |
| `openclaw_bug_report.json` | OpenClaw 调度配置（Cron: `30 9 * * 1,3,5`） |
| `config.py` | 禅道账密、产品 ID、飞书 Webhook 等配置 |

## 变更记录

| 版本 | 日期 | 变更内容 |
|------|------|---------|
| v1.0 | 2026-02 | 初版，全量 Bug 统计，09:00 触发 |
| v2.0 | 2026-03-03 | 改为近7天过滤；统计范围改为"zkMe 项目"；触发时间改为 10:00；林宇→林钰 |

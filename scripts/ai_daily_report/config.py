# -*- coding: utf-8 -*-
# ============================================================
# AI 测试日报 - 配置文件
# 请填写你的 API Key 和 Webhook 地址
# ============================================================

# ── DeepSeek API ──────────────────────────────────────────────
# 申请地址：https://platform.deepseek.com/api_keys
DEEPSEEK_API_KEY = 
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"  # DeepSeek-V3，性价比最高

# ── Tavily Search API ─────────────────────────────────────────
# 申请地址：https://app.tavily.com（免费额度每月1000次查询）
TAVILY_API_KEY = 

# ── 飞书 Lark Webhook ─────────────────────────────────────────
# AI 测试日报群
LARK_WEBHOOK_AI_REPORT  = "https://open.larksuite.com/open-apis/bot/v2/hook/f3c163a5-0253-41f4-b8c1-6ae1307d0c8b"
# Bug 日报群
LARK_WEBHOOK_BUG_REPORT = "https://open.larksuite.com/open-apis/bot/v2/hook/f3c163a5-0253-41f4-b8c1-6ae1307d0c8b"

# ── 禅道 ZenTao API ────────────────────────────────────────────
ZENTAO_BASE_URL   = "https://zt.bitkinetic.com"
ZENTAO_ACCOUNT    = "zhoushichuan"
ZENTAO_PASSWORD   = 
ZENTAO_PRODUCT_ID = 25   # zkMe 产品 ID

# ── 其他配置 ──────────────────────────────────────────────────
TIMEZONE = "Asia/Shanghai"
REQUEST_TIMEOUT = 60   # 单次请求超时（秒）
TAVILY_MAX_RESULTS = 8  # 每个搜索方向返回的最大结果数
VERIFY_SSL = False   # 公司网络有 SSL 拦截代理，需禁用证书验证

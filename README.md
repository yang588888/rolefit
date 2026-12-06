# RoleFit — 交付说明

> 最后更新：2026-12-06 · 全部验证通过（28/28 线上检查 + 59 单测 + E2E）

## 验证结果（最后一次全量跑）

| 检查项 | 结果 |
|---|---|
| GitHub Pages 全部页面（13 个） | ✅ 200 |
| 编码正确性（`—` / `✓` / 无乱码） | ✅ 通过 |
| Waitlist 表单结构 | ✅ 通过 |
| Config 降级逻辑（mailto） | ✅ 通过 |
| app.html 静态站 API 跳转 | ✅ 通过 |
| Render API `/health` | ✅ `{"status":"ok"}` |
| Render API `/api/tailor` 真实调用 | ✅ score=50, 1535 字符 |
| SEO canonical + meta | ✅ 通过 |
| 单元/集成测试 | ✅ 59 个全绿 |
| 浏览器 E2E | ✅ PASS，无页面错误 |

## 🚀 当前可访问地址

| 用途 | 地址 | 状态 |
|---|---|---|
| **主站（验证需求）** | **https://yang588888.github.io/rolefit/** | ✅ 最新版，含 waitlist |
| 在线试用（API） | https://rolefit-8vku.onrender.com/app.html | ✅ 可用（代码为旧版，但功能正常） |

> **策略说明**：Render 控制台在这台机器上无法稳定打开，自动部署也已断开。
> 已改用 **GitHub Pages 托管前端**（静态、全球 CDN、零配置），API 继续留在 Render。
> 落地页的 waitlist 表单在静态站上会自动降级为 `mailto:`，用于低成本验证需求。

## 验证需求（当前阶段）

落地页现在收集邮箱而非直接收款，因为 Dodo Payments 的产品需要 KYC 验证才能激活：

| 步骤 | 说明 |
|---|---|
| 1 | 访问 https://yang588888.github.io/rolefit/ |
| 2 | 在定价区填写邮箱，点 "Reserve my spot — $19" |
| 3 | 静态站上会打开邮件客户端，发到 hello@rolefit.app |

**判断标准（2 周内）**：

| 收集到的邮箱数 | 结论 |
|---|---|
| > 30 | 需求真实，值得做 KYC + 全力推广 |
| 10–30 | 边缘，需要优化文案再测 |
| < 5 | 痛点不够痛或渠道不对，换方向 |

## 已上线的历史记录

**公网地址：https://rolefit-8vku.onrender.com**（旧版代码）

| 验证项 | 结果 |
|---|---|
| `/health` | ✅ `{"status":"ok"}` |
| 落地页 / 试用页 / 3 个 SEO 页 / sitemap | ✅ 全部 200 |
| `POST /api/tailor` 真实调用 | ✅ 返回 match_score + 关键词 + LLM 产出 |
| 线上浏览器 E2E | ✅ **E2E PASS**，无页面错误 |
| 反编造机制 | ✅ 线上生效 |
| 部署耗时 | 35.6s（commit 99b6375） |

**托管**：Render（Singapore, Free 层）| **仓库**：github.com/yang588888/rolefit

## 本轮完成了什么

| 文件 | 作用 | 状态 |
|---|---|---|
| `01-定位卡.md` | 产品定位、人群、痛点、定价、获客渠道的决策依据 | ✅ 定稿 |
| `index.html` | 销售落地页（文案全部来自 Reddit 真实抱怨） | ✅ 已完成并通过浏览器渲染验证 |
| `styles.css` | 全站样式（响应式） | ✅ 完成 |
| `config.js` | 结账链接/免费试用链接的**唯一配置点** | ⚠️ 待替换占位符 |
| `privacy.html` | 隐私政策（支付 KYC 硬性前置） | ✅ 完成 |
| `terms.html` | 服务条款（支付 KYC 硬性前置） | ✅ 完成 |
| `refund.html` | 退款政策（支付 KYC 硬性前置） | ✅ 完成 |
| `preview.png` | 落地页渲染截图 | ✅ 验证用 |

## 如何验证

本地已起服务：`http://127.0.0.1:8899/`（进程 PID 2816）
若服务停止，重启：
```powershell
cd "C:\Users\Administrator\Documents\DSH\rolefit"
python -m http.server 8899
```

## 部署方案（选一）

| 方案 | 适用 | 步骤 |
|---|---|---|
| Cloudflare Pages（推荐） | 静态站，免费，全球 CDN | 连 GitHub 仓库或直传目录；绑自定义域名 rolefit.app |
| Vercel / Netlify | 同上 | 导入目录，绑域名 |

## 收款接入（唯一需要你本人出面的一步）

| 步骤 | 谁做 | 说明 |
|---|---|---|
| 1. 注册 Lemon Squeezy 或 Dodo Payments | **你**（需实名/KYC） | 两者都支持中国个人，作为 MoR 代处理 VAT/GST/税务 |
| 2. 创建产品 RoleFit Pro，$19 一次性 | 我可代操作界面指导 | 备好 pricing/legal 页（已完成） |
| 3. 拿到结账 URL | 你 | 形如 `https://xxx.lemonsqueezy.com/buy/xxxxx` |
| 4. 替换 `config.js` 里的 `checkoutUrl` | 我 | 一处替换，全站按钮自动生效 |

> 已知坑（来自真实案例）：开店前先备齐 pricing/legal 页；**别为改品牌重命名店铺**——slug 变了所有结账链接全挂且改不回。

## 收款闭环（本轮新增）— 付款→额度真正打通

| 项目 | 说明 | 验证 |
|---|---|---|
| `service/license_store.py` | License key → 剩余额度，文件持久化、幂等发卡、线程安全 | 7 测试 |
| API license 逻辑 | 有合法 key → 扣 1 次额度、绕过 IP 限流；额度用尽 → 402；无 key → IP 限流 | 4 测试 + 真实 API 闭环 |
| 发卡端点 `POST /api/license/issue` | 受 `X-Admin-Token` 保护，支付成功后调用发 10 次 | 3 测试 + 真实调用验证 |
| 前端 license 输入框 | 付款后输入 key 解锁额度 | E2E 通过 |

**真实闭环验证**：发卡(10) → 调用 1 次 → 额度变 9 → 错误 token 被拒 403 ✅

### 支付平台自动发卡（已完成，配 webhook 即生效）

`service/webhook.py` 处理 Lemon Squeezy webhook：
- 验证 `X-Signature`（HMAC-SHA256 over raw body，恒定时间比较）
- `order_created` + `status=paid` + 非 test_mode → 自动发 `ROLE-<订单号>` 10 次额度
- 幂等：重复 webhook 不重复发卡

**真实端到端验证**：正确签名 → `200 {issued:true, license_key:ROLE-998877}`；错误签名 → `401` ✅

**KYC 后要做的配置**（在 Lemon Squeezy Settings → Webhooks）：
| 项 | 值 |
|---|---|
| Webhook URL | `https://你的API/api/webhook` |
| 事件 | 勾选 `order_created` |
| Signing Secret | 自定义随机串 → 填入环境变量 `LEMONSQUEEZY_WEBHOOK_SECRET` |

> 用户付款后，前台输入收到的 license key（订单号即 key，可写在结账成功页/邮件里）即可解锁 10 次。

## 上线前加固（本轮新增）

| 项目 | 说明 | 验证 |
|---|---|---|
| 速率限制 | 5 次/小时/IP，防公开 API 被滥用烧钱 | 限流器 5 测试 + API 层 2 测试 |
| 复制/下载按钮 | 用户可复制结果或下载 .md | E2E 验证按钮出现 |
| 单位经济测算 | `unit-economics.md`：盈亏平衡=月 1 单，$1K/月=56 单 | 基于 DeepSeek 真实定价 |
| 模型决策 | 实测 flash 会压缩细节 → 保留 deepseek-chat（成本差可忽略，正确性优先） | 真实 API 对比验证 |
| 反压缩 prompt | 强制保持完整句子和原始长度 | E2E 输出从 163→1031 字符 |

## 冷启动资产（本轮新增）

| 文件 | 作用 |
|---|---|
| `seo/` (3 个页面) | 针对真实长尾词：tailor resume to job description / ATS keywords / best AI resume tailor |
| `sitemap.xml` + `robots.txt` | SEO 基础设施 |
| `COLD-START-发帖物料.md` | 4 个可直接发的 Reddit 帖 + 回复话术库 + 发布节奏表 |
| `DEPLOY-部署指南.md` | Cloudflare Pages + Render 部署步骤 + 一键脚本 |
| `render.yaml` + `requirements.txt` | Render 一键部署配置 |

## 本轮新增：核心 MVP 已完成（TDD 红-绿-重构）

| 文件 | 作用 | 状态 |
|---|---|---|
| `service/tailoring.py` | 核心逻辑：JD 关键词提取、prompt（含反编造铁律）、匹配分、幻觉检测 | ✅ 完成 |
| `service/llm_adapter.py` | DeepSeek LLM 适配器（密钥走环境变量，绝不硬编码） | ✅ 完成 |
| `service/api.py` | 统一服务：同源托管静态页 + `POST /api/tailor` + `/health` | ✅ 完成 |
| `app.html` | 免注册试用页（落地页承诺的"免费试用第一版"钩子） | ✅ 完成 |
| `tests/` | 19 个单元测试 + 1 个真实浏览器 E2E | ✅ 全绿 |

### 验证证据
- **单元测试**：`cd rolefit && python -m unittest discover -s tests -v` → **19 tests, OK**
- **真实 LLM 端到端**：DeepSeek 真实产出定制简历，关键词对齐、细节保留、反编造 ✅
- **浏览器 E2E**：`node tests/e2e.mjs` → 自动填表、点按钮、结果渲染、幻觉警告触发 → **E2E PASS**，无页面错误
- **服务**：`http://127.0.0.1:8900/`（静态页+API 同源），`/health` 返回 ok

### 产品 bug 修复记录（诊断循环）
首次真实测试发现模型编造了原简历没有的 SQL 技能。按诊断纪律：建立能变红的回归测试 → 强化 prompt 反编造铁律 → 新增 `detect_fabricated_keywords` 后处理层 → 前端黄色警告提示用户复核。修复后 E2E 验证：模型不再编造，警告层仍作为兜底。

### 代码评审修复记录（双轴：标准 + 规格）
两个并行评审发现的真实问题，均已修复并加回归测试：
| 问题 | 轴 | 修复 |
|---|---|---|
| 固定 25 词表漏掉 Go/Rust/Terraform 等领域词 | 规格 | 改为"已知词标准化 + JD 自动发现"混合提取 |
| `Git` 子串误命中 `digital` | 标准 | 全部匹配改词边界正则 |
| 内部异常 `str(exc)` 泄漏给客户端 | 标准 | 通用错误文案 + 服务端 `logging` 记录 |
| CORS `*` 过宽致 PII 滥用面 | 标准 | 去通配；同源部署无需 CORS，需分域时走白名单 |
| 服务绑定 `127.0.0.1` 无法云端部署 | 规格 | 改 `HOST/PORT` 环境变量，默认 `0.0.0.0` |
| 匹配度只有百分比无文字说明 | 规格 | 新增 `match_summary`（已具备/缺失关键词） |
| 通用标题词（Product/Leader/Senior）被当关键词 | 规格 | 扩充停用词表 |
| 复合词与前缀重复（product-led growth / product-led） | 质量 | 前缀去重 |

**仍待办（依赖用户 KYC，非代码问题）**：真实结账链接、付款校验 + 10 次配额鉴权。

### 启动方式
```powershell
$line = Get-Content "C:\Users\Administrator\.dsh\.credentials.yaml" | Where-Object {$_ -match '^\s*DEEPSEEK_API_KEY:'} | Select-Object -First 1
$env:DEEPSEEK_API_KEY = ($line -split ':',2)[1].Trim()
cd "C:\Users\Administrator\Documents\DSH\rolefit\service"
python api.py   # http://127.0.0.1:8900
```

## 下一步

拿到结账链接后：
1. 挂真链接 → 用 `PRESELL-验证脚本.md` 做 48 小时付费意愿验证
2. 有人真付款 → 进入 TDD 开发核心 workflow（粘贴简历+JD → 定制简历）
3. 冷启动 → r/ResumeTips 等社区发帖 + 目录提交

> 铁律：没有收款链接的产品只是仓库里的库存。先收款，再写代码。

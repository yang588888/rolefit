# RoleFit — 部署指南

> 目标：把产品部署到公网，拿到一个能发给真人用的 URL。
> 架构：静态页（落地页 + SEO 页 + 试用页）和 API 分开托管。

## 方案（推荐）：静态页 Cloudflare Pages + API Render

### A. 部署 API 到 Render（免费层可验证）

| 步骤 | 操作 |
|---|---|
| 1 | 把 `rolefit/` 目录初始化为 Git 仓库并推到 GitHub：`cd rolefit; git init; git add .; git commit -m init; git remote add origin <你的仓库>; git push` |
| 2 | 打开 Render → New Web Service → 连这个仓库 |
| 3 | Render 会自动读到 `render.yaml`（build/start 命令已配好） |
| 4 | 在环境变量里填 `DEEPSEEK_API_KEY`（值从 `~/.dsh/.credentials.yaml` 取，**不要把值写进仓库**） |
| 5 | 部署完成后拿到 URL，形如 `https://rolefit.onrender.com` |
| 6 | 验证：`https://rolefit.onrender.com/health` 应返回 `{"status":"ok"}` |

### B. 部署静态页到 Cloudflare Pages

| 步骤 | 操作 |
|---|---|
| 1 | Cloudflare Dashboard → Workers & Pages → Create → Pages → 连同一个 GitHub 仓库 |
| 2 | Build command 留空（纯静态），Output directory 填 `/`（根目录） |
| 3 | 部署后拿到 `https://rolefit.pages.dev` |
| 4 | 绑自定义域名 `rolefit.app`（DNS 里加 CNAME） |

### C. 把前端指向真实 API（关键一步）

打开 `app.html`，找到这行：
```js
var API = "/api/tailor";
```
改成 Render 的 API 地址：
```js
var API = "https://rolefit.onrender.com/api/tailor";
```
（我已在代码里留了这个覆盖位。）

### D. 收款链接

拿到 Lemon Squeezy / Dodo 的结账 URL 后，改 `config.js` 一处：
```js
checkoutUrl: "https://你的真实结账URL",
```
全站按钮自动生效。

## 一键脚本（登录 GitHub 后我可代跑）

用户完成 `gh auth login` 后，我执行以下即可完成 A+B 的代码推送部分：
```powershell
cd C:\Users\Administrator\Documents\DSH\rolefit
git init
git add .
git commit -m "RoleFit: landing page + SEO + MVP API"
git branch -M main
git remote add origin <USER_REPO_URL>
git push -u origin main
```
> 敏感文件检查：`config.js` 里的结账 URL 是占位符，无真实密钥；`DEEPSEEK_API_KEY` 只在环境变量，**不进仓库**。

## 收款 webhook 配置（KYC 后）

在 Lemon Squeezy Settings → Webhooks 创建：
- URL：`https://你的API/api/webhook`
- 事件：`order_created`
- Signing Secret：记下这个随机串，填到 Render 环境变量 `LEMONSQUEEZY_WEBHOOK_SECRET`

付款成功后系统自动发 `ROLE-<订单号>` 的 10 次额度。把这个 key 展示在结账成功页或确认邮件里，用户输入即用。

## 部署检查清单

- [ ] `/health` 返回 ok
- [ ] 首页、试用页、3 个 SEO 页都能打开
- [ ] 试用页填内容能返回定制结果
- [ ] 结账按钮指向真实 URL（KYC 后）
- [ ] `rolefit.app` 域名绑定 + HTTPS
- [ ] sitemap 提交到 Google Search Console

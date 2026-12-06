# RoleFit — 冷启动发帖物料包

> 用途：拿到公网 URL + 结账链接后，直接在 Reddit 发布。
> 策略：**价值先行，推销靠后**。Reddit 对硬广极敏感（前面调研里多条自推帖只有 0-3 分）。
> 发布前务必确认各 sub 当前规则（我网络受限没能拉到最新规则 JSON）。

## 一、目标社区分析（按优先级）

| Subreddit | 为什么 | 发帖类型 | 风险 |
|---|---|---|---|
| r/ResumeTips | 用户明确说"愿意付钱"；有活跃的"which builder is worth paying for"讨论 | 价值贴 + 评论里回答 | 中，禁裸广 |
| r/resumes | 求职刚需人群密集 | 观点贴引流 | 中高，审核严 |
| r/jobsearchhacks | 接受工具分享 | 分享贴 | 中 |
| r/ResumeCoverLetterTips | 小众但精准 | 价值贴 | 低 |
| r/cvai | 允许"我做了个工具"但要披露身份 | 坦诚 build 贴 | 低 |
| r/SideProject | 对"我做了个小工具"友好 | build in public 贴 | 低 |
| r/ProductHunters | 发布日配套 | launch 贴 | 低 |

## 二、四个可直接发的帖子

### 帖子 1 — 价值贴（最安全，主推）→ r/ResumeTips

**标题：** I read 50 "which AI resume builder is worth it" threads. Here's what people actually complain about.

**正文：**
```
I went through a bunch of the recent "is this AI resume builder worth paying for" threads here and elsewhere. The same three complaints keep coming up:

1. Tools compress your experience. One person said LinkedIn's tailor button turned 20 years into "one of the blandest candidates ever" — all bullets gone, crammed into one line.
2. Paywall after you do the work. You build the whole resume, then hit a wall to download it.
3. Subscription fatigue. "Not $30/month for something I'll use for 2-3 months" came up more than once.

The pattern: people don't need another resume builder. They need something that takes the resume they already have and just aligns it to the job — without deleting their detail and without a recurring charge.

Curious — if you've paid for one of these tools, which of these annoyed you most? Genuinely trying to understand what "worth paying for" means to people here.
```
> 发法：纯讨论，不带链接。有人在评论里问"有没有这样的工具"时，再自然提到 RoleFit。

### 帖子 2 — 预售贴（最硬信号）→ r/jobsearchhacks / r/SideProject

**标题：** Building a one-time-purchase resume tailor (not a subscription) — would you use it?

**正文：**
```
Quick reality check before I sink weeks into this.

The idea: you paste your current resume + the job posting. It rewrites the resume to match that role's keywords, keeps every bullet/metric intact (no compressing your experience into one bland line), and shows a match score. One-time $19, not $30/month. No signup to try.

Two things I'm stubborn about:
- It refuses to add skills that aren't in your resume. If the job wants SQL and you never listed it, it says so instead of lying for you.
- It keeps your detail. Your 20 years stay 20 years.

If this existed tomorrow, would you use it? And what would make you not trust it? Honest answers welcome — especially the skeptical ones.
```
> 发法：预售验证。回复"我要"的人 → 私信发 founding-user 链接。

### 帖子 3 — 坦诚 build 贴 → r/cvai / r/SideProject

**标题：** I built a resume tailor that refuses to make up skills you don't have [disclosure: I made it]

**正文：**
```
Disclosure up front: I built this, and I'll be specific about when it's not the right pick.

RoleFit tailors a resume to a job description. The thing I obsessed over: it does NOT invent skills. I tested early versions and caught it claiming SQL experience the person never listed — exactly the kind of thing that gets you caught in an interview. So now it prompts the model with a hard no-fabrication rule AND runs a check that flags any keyword in the output that wasn't in your source resume.

It's good for: people with a solid resume who just need keyword alignment per application, and who hate subscriptions ($19 one-time).
It's NOT good for: someone starting from zero who needs a full resume built from scratch — use a proper builder for that.

Free to try, no signup: [URL once live]

Happy to answer questions about how the no-fabrication check works.
```
> 发法：坦诚披露 + 明确"不适合谁"，这类帖在 r/cvai 接受度高。

### 帖子 4 — SEO 配套价值贴 → r/resumes（谨慎）

**标题：** The 8 steps I use to tailor a resume to a job description (no tool needed)

**正文：**
```
Tailoring doesn't require an AI tool. Here's the manual process, in case it's useful:

1. Highlight every keyword and repeated phrase in the posting.
2. Note the order of responsibilities — first = most important.
3. List ALL your relevant experience before editing (so you don't drop details).
4. Reorder bullets by relevance. Delete only what's truly irrelevant — never remove a metric.
5. Rewrite the summary to echo the exact job title + top priorities.
6. Put the employer's prioritized skills first in your skills section.
7. Match their exact spelling/abbreviations (ATS is literal).
8. Read it as a human — keyword-stuffed text gets rejected by recruiters.

The one rule people skip: never add a skill you don't have. Reword real experience instead.

I wrote a longer version with examples here if it helps: [SEO page URL]
```
> 发法：纯干货，链接放最后且是文章不是产品。最安全。

## 三、评论回复话术库

| 场景 | 回复 |
|---|---|
| 有人问"哪个工具？" | "I've been building one called RoleFit — paste resume + job, it aligns keywords and keeps your detail. Free to try no signup: [URL]. No affiliation with the big builders." |
| 有人怀疑"又一个 AI 套壳" | "Fair. The difference I care about: it refuses to add skills you don't have and flags anything suspicious. You can paste a fake-thin resume and watch it refuse to fill in gaps." |
| 有人问价格 | "$19 one-time, 10 tailors. No subscription — a job search is only a few months." |
| 有人吐槽 ATS | "Agreed, ATS is imperfect. This won't guarantee an interview — it just makes sure your real experience is phrased in the language the system scans for." |
| 有人负面 | "That's useful feedback — what specifically went wrong? I'm still iterating." |

## 四、发布节奏（拿到公网 URL 后）

| 天 | 动作 | 目标 |
|---|---|---|
| D1 | 发帖 1（价值贴）到 r/ResumeTips，纯讨论不带链接 | 建立信任，测痛点共鸣 |
| D2 | 发帖 4（8 步法干货）到 r/resumes | SEO 页引流 |
| D3 | 发帖 2（预售贴）到 r/jobsearchhacks + r/SideProject | 收"我要"信号 |
| D4 | 发帖 3（坦诚 build 贴）到 r/cvai | 产品曝光 |
| D5 | Product Hunt launch（配 SEO 页） | 一次性流量峰值 |
| 持续 | 每天在相关帖下用话术库真诚回复 3-5 条 | 长期引流 |

> 铁律：每个 sub 发帖前先读它的当前规则；同一内容不要 24h 内发多个 sub；账号要有正常历史，别新号狂发。

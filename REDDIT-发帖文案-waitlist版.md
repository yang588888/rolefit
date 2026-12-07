# RoleFit — Reddit 发帖文案（Waitlist 版）

> 更新：2026-12-07
> 模式：**免费试用 + $9 早鸟预约**（不收钱，先验证需求）
> 主链接：`https://yang588888.github.io/rolefit/`
> 原则：**价值先行，链接靠后**。Reddit 对硬广极敏感。

---

## 发布顺序（照这个顺序，别乱）

| 天 | Subreddit | 帖子 | 带链接？ | 目的 |
|---|---|---|---|---|
| D1 | r/ResumeTips | 帖子 1（价值讨论） | ❌ | 建立信任，测痛点 |
| D2 | r/resumes | 帖子 4（8 步法干货） | ✅ 结尾 | SEO + 引流 |
| D3 | r/jobsearchhacks | 帖子 2（waitlist 邀请） | ✅ 中间 | 收预约意向 |
| D4 | r/SideProject | 帖子 3（build in public） | ✅ | 产品曝光 |
| D5 | r/cvai | 帖子 3 改版 | ✅ | 精准人群 |

> **铁律**：同一内容 24 小时内不要发多个 sub。账号要有正常历史（新号先养几天）。

---

## 帖子 1 — 价值讨论（最安全，先发这个）

**发到**：r/ResumeTips
**标题**：
```
I read ~50 "is this AI resume builder worth paying for" threads. The same 3 complaints keep showing up.
```

**正文**（直接复制）：
```
Spent a few evenings going through the recent threads here about whether AI resume builders are worth paying for. Three complaints repeat over and over:

1. **They compress your experience.** Someone said LinkedIn's "tailor my resume" button turned 20+ years into "one of the blandest candidates ever" — bullets gone, everything crammed into one line.

2. **Paywall after you've done the work.** You build the whole resume, then hit a wall when you try to download it.

3. **Subscription fatigue.** "Not $30/month for something I'll use for 2-3 months" came up more than once.

The pattern I'm seeing: people don't want another resume *builder*. They want something that takes the resume they already have and aligns it to a specific job — without deleting their detail, and without a recurring charge.

Genuinely curious: if you've paid for one of these tools, which of those three annoyed you most? And is there a version of this you *would* pay for?
```

> **发法**：纯讨论，**绝对不放链接**。有人在评论里问"有没有这样的工具"时，再自然提一句。

---

## 帖子 2 — Waitlist 邀请（核心转化帖）

**发到**：r/jobsearchhacks（或 r/SideProject）
**标题**：
```
I built a resume tailor that refuses to invent skills you don't have. Free to try, no signup.
```

**正文**：
```
Disclosure: I built this.

The problem I kept hitting: every job posting wants slightly different keywords, so I was manually rewording my resume in Google Docs for the tenth time. The existing tools either compress everything into generic mush or charge $30/month for something I'd use for two months.

So I built RoleFit. Paste your resume + the job posting, get a tailored version that:
- keeps every bullet, metric and number (no compressing 20 years into one line)
- aligns keywords to that specific role
- **refuses to add skills you don't have** — if the job wants SQL and you never listed it, it tells you instead of quietly making it up
- shows a match score

It's free to try, no signup, nothing stored.

**https://yang588888.github.io/rolefit/**

I'm still finishing payment verification, so it's not charging yet — but if you try it and find it useful, there's a waitlist on the page for early access (early birds get it at $9 instead of the planned $19).

Would genuinely like to know: does the "refuses to invent skills" thing matter to you, or do you just want it to make you look as good as possible? Honest answers welcome, especially skeptical ones.
```

> **发法**：这是主转化帖。回复里有人问细节就认真答，不要复制粘贴。

---

## 帖子 3 — Build in public（r/SideProject / r/cvai）

**发到**：r/SideProject
**标题**：
```
Built a resume tailor in a weekend. The hardest part wasn't the AI — it was stopping it from lying.
```

**正文**：
```
Sharing because the technical part turned out to be the easy bit.

What it does: paste resume + job description → get a version tailored to that role, with keywords aligned and every detail preserved.

**The problem I didn't expect:** early versions would happily claim skills the person didn't have. The job said SQL, the resume didn't mention SQL, and the model wrote "utilized SQL for data analysis" anyway. That's the kind of thing that gets you destroyed in an interview.

So I added two layers:
1. A hard no-fabrication rule in the prompt
2. A post-check that flags any keyword appearing in the output but not in the source resume

Now it tells you "SQL is not in your resume" instead of faking it.

Stack: plain Python (stdlib http server), no framework, no database. Frontend is static HTML/JS. Total cost to run: under $10/month.

Free to try, no signup: https://yang588888.github.io/rolefit/

Happy to answer anything about the no-fabrication check or the prompt design.
```

---

## 帖子 4 — 8 步法干货（引流 SEO 页）

**发到**：r/resumes
**标题**：
```
The 8 steps I actually use to tailor a resume to a job description (no tool required)
```

**正文**：
```
Tailoring doesn't need an AI tool — here's the manual process, in case it's useful:

1. **Highlight every keyword and repeated phrase** in the posting. Repetition = priority.
2. **Note the order of responsibilities.** First listed is usually most important.
3. **List ALL your relevant experience first**, before editing. This stops you from accidentally dropping details while rewriting.
4. **Reorder by relevance, don't delete.** Move the most relevant bullets up. Never remove a metric or a number — those are your strongest signals.
5. **Rewrite the summary** to echo the exact job title and the top 2-3 priorities.
6. **Put the employer's prioritized skills first** in your skills section.
7. **Match their exact spelling and abbreviations.** ATS matching is often literal — if they write "B2B SaaS", don't write "business-to-business software".
8. **Read it as a human at the end.** Keyword-stuffed text gets rejected by the recruiter even if it passes the bot.

The one rule people skip: **never add a skill you don't have.** Reword real experience instead. It gets caught in the interview.

I wrote a longer version with examples here if useful: https://yang588888.github.io/rolefit/seo/tailor-resume-to-job-description.html
```

> **注意**：链接指向**文章**不是产品页，这样更安全。

---

## 评论回复话术（有人问才用）

| 场景 | 回复 |
|---|---|
| "What tool is this?" | "I built it — it's called RoleFit. Paste resume + job, it aligns keywords and keeps your detail. Free to try, no signup: https://yang588888.github.io/rolefit/ — no affiliation with any of the big builders." |
| "Isn't this just ChatGPT?" | "Fair question. You can prompt ChatGPT to do it — I did for months. The difference: this refuses to add skills you don't have and flags anything suspicious. Try pasting a thin resume and watch it refuse to fill the gaps." |
| "How much?" | "Free to try right now. When payment verification finishes it'll be $19 one-time for 10 tailors — early birds on the waitlist get $9. No subscription." |
| "Does it pass ATS?" | "It won't guarantee an interview. What it does is make sure your real experience is phrased in the language the system scans for — which is the part most people get wrong." |
| "This is spam" | "Fair. I'm not going to pretend otherwise — I built it and I'm sharing it. If it's not useful, ignore it. If you try it and it sucks, tell me why and I'll fix it." |
| Someone shares a bad experience | "That's useful — what specifically went wrong? I'm still iterating and I'd rather know." |

---

## 发帖前必做检查

| 检查项 | 说明 |
|---|---|
| 账号年龄 | 新号先养 3-5 天，正常浏览+评论，别一上来就发链接 |
| 各 sub 规则 | 发前读一遍 sidebar，r/resumes 和 r/ResumeTips 对自推很敏感 |
| 链接格式 | 用完整 URL，不要用短链（会被判为 spam） |
| 图片 | 可附一张产品截图（结果页），但不要做成广告图 |
| 时间 | 美东时间上午 8-10 点发（对应你的晚上 9-11 点） |

---

## 发完后怎么判断效果

运行数据看板：

```powershell
python C:\Users\Administrator\Documents\DSH\rolefit\tools\check_stats.py
```

| 结果 | 结论 |
|---|---|
| 浏览量涨但 intent = 0 | 文案没打动人，改定价区 |
| 浏览量 + intent 都涨 | 需求真实，继续发 |
| 发帖 24h 后浏览量 < 20 | 帖子被删了或沉了，换 sub 重发 |
| 单帖带来 > 100 浏览 | 这个 sub 是你的主战场，深耕 |

---

## 一句话提醒

**别指望一发就爆。** 大多数成功案例是发了 20-50 次才找到第一个有效渠道。你现在的任务不是"发一个爆款"，而是**用最低成本找到哪个 sub、哪种说法有反应**。

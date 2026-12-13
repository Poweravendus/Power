# Newsletter runbook (daily, weekly, monthly)

Scheduled sessions follow this file. Repo: Poweravendus/Power, branch `claude/peaceful-bardeen-pk5tbx`. Folder: `research/_themes/newsletters/`. No PR, no merge.

## Fixed rules
- PDF is the deliverable. Plain words for a non-specialist, glossary terms explained. Rs. and Rs. crore. No em dashes or en dashes.
- No inline source links: date every fact in the text; sources go in "Notes and sources" at the end.
- Management and broker views are labelled opinion. Valuations are rough ranges (bear, base, bull) and labelled so.
- **Freshness first (non-negotiable):** before writing, run a live web search for the last 24 hours (daily) or 7 days (weekly, monthly) on: RBI, inflation, GDP, rupee, crude, gold, US Fed and tariffs, monsoon/crops, and every theme in the current ranking. Then StockScans getNews for every named stock. A letter that misses a major policy move is a failed letter (the first December monthly missed the 4-Dec-2026 RBI hike).
- The user's email is private. Never put it in any external request.

## New on radar scan (every daily and weekly, added 13-Dec-2026)
The letters must not only track last month's themes. The user's rule: "we can't stick to one thing for a whole month". Cybersecurity was missed in the week of 3-11 Dec-2026 even though its triggers (NSA warning 3-Dec, Microsoft warning 8-Dec, RBI Q-SAFE 2029 deadline 9-Dec) were in our raw news.
Every **daily** runs four open scans before writing, and puts anything that passes in section "New on radar", tagged NEW, with a call of watch, research or drop:
1. Open news scan: StockScans getNews with no company filter (limit 50, today) plus web search "India stocks sector rally today" and "global sector stocks surge today". Look for a policy, event or demand shift that creates new spending.
2. Price scan: getSectorStrength (top movers by 1M change) and any group of 3 or more related stocks up 10% or more in a week, on or off our list.
3. Global scan: the biggest US, Europe and Asia sector moves of the day, and whether an Indian listed company has the same driver.
4. Regulator scan: RBI, SEBI, ministries, CERT-In, PIB: documents with dates or budgets.
Every **weekly** adds an open filings scan: searchDocuments groupBy=company for candidate phrases from the week's news and for the standing list in `radar_phrases.txt`; compare company counts with the same window a year earlier, normalised by the control phrase "working capital". A NEW item that appears in two dailies gets a full theme section in the weekly. The **monthly** re-ranks all themes from scratch.
Log new themes in `calls.json` as a watch call at the last close, and add their triggers to `triggers.json`.

## Steps for every run
1. Clone or pull the branch. If push is refused, attach the repo with add_repo (Poweravendus/Power, push).
2. Read the latest monthly (`../monthly/RADAR_YYYY-MM.md`) for the current ranking, named stocks and calls; read `triggers.json` and `calls.json`.
3. Pull data: StockScans getPriceReturns (max 10 per call) for indices and every named stock; getMarketBreadth; getSectorStrength; getNews for named stocks; searchDocuments for new phrases (weekly/monthly); getManagementInterviews (weekly/monthly).
4. Write the letter from the template (`TEMPLATE_daily.md`, `TEMPLATE_weekly.md`; monthly follows the December 2026 edition's structure) into `daily/YYYY-MM-DD.md`, `weekly/YYYY-MM-DD.md` or `../monthly/RADAR_YYYY-MM.md`.
5. Update `triggers.json`: status and last_change for every trigger that moved.
6. Update `calls.json`: set `latest` = {date, prices{ticker: close}, nifty, smallcap} for every call. For any call whose `due_3m` or `due_6m` has passed and whose check is empty, write the check {date, ret, bench_ret, excess, verdict} using the rule in the file. New calls from a weekly or monthly go in with entry prices = last close.
7. Build the page and PDF:
   `python3 ../monthly/build_page.py SRC.md /tmp/out/NAME "Tab text" "Headline" "SPLIT"` where SPLIT is `## Part 1.` (monthly) or `## 1.` (daily, weekly). Then
   `google-chrome --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf=OUT.pdf file:///tmp/out/NAME_print.html`.
   Check page count with pdfinfo (daily should be about 2-3 pages).
8. Copy the page to `editions/<type>-<date>.html` and the PDF to `pdf/`; add an entry at the top of `manifest.json` {type, date, id, title, headline, html, pdf, md}.
9. Run `./build_dashboard.sh /home/claude/dash_out (files under /tmp cannot be published)`, then publish to the dashboard artifact (slug `5823c9a5-7df9-41dc-a050-14bb7085305c`) with publish_files in patch mode: index.html, manifest.json, calls.json, the new edition HTML and PDF. Get the live version first with get_artifact.
10. Copy the PDF to `/mnt/project-files/theme-engine/newsletters/<type>/`.
11. Commit (`git -c user.name="Claude" -c user.email="noreply@anthropic.com"`) and push to the branch.
12. Post in the project: one line with the headline, the PDF attached, and the dashboard link. Lead with anything urgent (a trigger hit, a call changed).

## Schedule (Asia/Calcutta)
- Daily: Monday to Friday, 7 PM IST, from Monday 7-Dec-2026. Skip exchange holidays (say so in one line instead).
- Weekly: Saturday, 9 AM IST.
- Monthly: first Sunday of the month, 9 AM IST.

# AccessCatalog | G6 Accessibility-First Catalog

**BJUT · Theoretical Foundations of Software Engineering · Fall 2026 · AccessCatalog v2**

AccessCatalog lets a reader find a book, check available copies, borrow or return a title and join a reservation queue using the keyboard. A librarian can review overdue loans and record settlements. The local demo uses synthetic books and accounts. No real payments or emails are sent.

[Weekly reports](weekly-reports/README.md) · [Requirements and stories](docs/srs.md) · [Test results](docs/verification.md) · [Current estimate](docs/metrics-estimate.md)

## Run locally

Use Python 3.11 or later with SQLite. Open a terminal in the repository root, the folder containing `cli.py`. The application uses only the Python standard library.

**Windows 快速启动**　双击 `start-demo.cmd`，打开 [http://127.0.0.1:8000/](http://127.0.0.1:8000/)。首次启动会创建演示库，之后保留上次操作。按 Ctrl+C 停止服务。

**界面语言**　可直接打开[简体中文](http://127.0.0.1:8000/?lang=zh)或 [English](http://127.0.0.1:8000/?lang=en)。首次访问首页时跟随浏览器语言。右上角的语言菜单可随时切换，浏览器会记住选择。示例图书支持中英文检索，例如“无障碍”或“数据库”。导入的其他图书保留原始书目信息。

For a fresh demo on any platform, run these commands in order.

```sh
python cli.py --db fresh.sqlite3 demo
python cli.py --db fresh.sqlite3 serve
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). On later runs, repeat only the second command. To start over, choose a new filename in both commands. The demo command refuses to overwrite an existing database. The Windows launcher uses `training.sqlite3`.

### 无障碍设置与键盘操作

页首的“无障碍设置”可调整文字大小（100% 至 200%）、显示模式、焦点边框及字间距。设置保存在当前浏览器中。快捷键默认开启，可在设置中关闭。Mac 按 Option，Windows 按 Alt，搭配 S 或 1 定位检索、A 或 2 打开设置、L 或 3 跳到账户。数字使用主键盘上排。按 Esc 关闭设置或从详情标题及按钮返回原结果。升级后首次加载会重新启用旧版默认关闭的快捷键。

### Try the keyboard and circulation paths

Use Tab, Shift+Tab and Enter. The four demo accounts share the training-only password `CatalogDemo!`. Sign out between accounts.

| Task | Steps | Expected result on a fresh demo |
|---|---|---|
| Restore focus | Search for `accessibility`, open the second result and activate Back. | Focus returns to the second result, *Web Accessibility*. |
| Recover from an error | Submit a blank query, then search for `unmatched-xyz`. | The first message asks for input. The second explains that no records matched. |
| Check the debt rule | Sign in as `reader`, return both B001 copies and try to borrow *Web Accessibility*. | The return incurs CNY 62. Borrowing pauses because the balance exceeds CNY 50. |
| Resolve the block | As `desk`, record settlement for `reader`. Sign back in as `reader` and retry. | The loan succeeds if a copy is available. |
| Collect a hold | As `jun`, return B005. Sign in as `mei` and collect the reserved copy. | Mei receives a pickup notice and can borrow the copy. |

### Use a separate local catalog

Run `python cli.py init` to load the five sample titles into an empty default catalog. Run `python cli.py staff` to create a librarian, then `python cli.py serve` to start the service. Patrons can register in the browser. A librarian can import a JSON array with `python cli.py import books.json` using the [sample format](data/sample_catalog.json). A rejected row rolls back the whole batch. Keep local databases and personal data out of Git.

## Run the checks

Install the development tools once, then run the checks from the repository root. The HTTP test opens a temporary local port. It needs permission to connect to the loopback interface.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check .
python check_model.py
python benchmark.py
```

For the optional browser check, install Node.js and npm. Use the Chromium command below or set G6_BROWSER=chrome for installed Chrome. Keep port 18846 free. The script launches a separate server with a temporary demo database.

```sh
node --check web/app.js
npm install --no-save --package-lock=false playwright-core@1.66.1 axe-core@4.14.1
npx playwright-core install chromium --only-shell
node browser-check.cjs
```

### Current v2 evidence

| Check | Local result | Evidence |
|---|---|---|
| Python tests | 41 cases and 4 subtests passed | [v2 pytest output](report/validation/pytest.txt) |
| Policy development | 12 failures and 5 passes initially, then 17 passes before and after refactoring | [TDD transcript](docs/TDD-TRANSCRIPT.md) |
| Borrowing rule | 24 transitions checked in a one-patron, one-copy model | [Model trace](evidence/modellog.txt) |
| Search latency | 9.56 / 11.82 / 53.60 ms p95 for 1 / 500 / 10,000 matches; 100 timed calls per workload | [v2 samples](report/validation/measure.json) |
| Keyboard workflow | Selected focus, recovery, settlement and reservation paths passed in Chrome | [v2 browser log](report/validation/browser.txt) |

The benchmark measures the local search service. Device speed, browser rendering and broader queries can change the user experience. The [20-task participant protocol](docs/acceptance.md) and human screen-reader evaluation are pending. We make no WCAG conformance claim.

## Project documents

| Week | Deliverables |
|---|---|
| 1–2 | [Product vision](docs/vision.md) · [Process](docs/process.md) |
| 3–4 | [Requirements and story appendix](docs/srs.md) · [Model and feature list](docs/requirements-model.md) |
| 5–6 | [Design](docs/design.md) · [Architecture](docs/architecture.md) |
| 7 | [Security and privacy](docs/security-privacy.md) · [Review log](docs/qa-reviews.md) |
| 8–9 | [Test design](docs/test-design.md) · [Formal safety property](docs/formal.md) |
| 10 | [Metrics and estimation](docs/metrics-estimate.md) · [Current weekly report](weekly-reports/WR10.md) |
| 11 | [RMMM and ethics](docs/rmmm-ethics.md) · [DevOps](docs/devops.md) · [WR11](weekly-reports/WR11.md) |
| 12 | [Final report](report/main.pdf) · [WR12 and demonstration plan](weekly-reports/WR12.md) |

## Final report and submission

The [35-page final report](report/main.pdf) includes the three student IDs,
a clickable contents page, course sections 1–12, implementation, conclusions and three
appendices. Its LaTeX source is [report/main.tex](report/main.tex). Upload the contents of
the report folder to Overleaf and set main.tex as the main document. All report figures
use black-and-white styling.

The [weekly index](weekly-reports/README.md) lists WR01–WR12. WR01–WR10 come from the
supplied archive; WR11 and WR12 document the current package, policies and demonstration
preparation. Confirm the actual speakers, presentation outcomes and the course release
tag v1.0 on the reviewed Git commit. The v2 label identifies the application revision.
The [acceptance protocol](docs/acceptance.md) awaits participant outcomes.

Run the extended benchmark from the repository root with
python report/validation/measure.py. Its JSON output includes every sample and source counts.
Historical Week 10 evidence remains in the evidence folder. Current v2 evidence is in
report/validation.

## Team roster

```text
Group ID: G6
Theme: Accessibility-First Catalog
Student IDs:
  S202588071
  S202688286
  S202688279
AI tools used: OpenAI Codex
```

[Team repository](https://github.com/yangyan0921/ProjectTemplate) · [Course specification](https://github.com/fswarisdar/BJUT_TFSE/blob/main/ProjectTemplate/ProjectSpec.md)

## AI use declaration

OpenAI Codex generated portions of the application, test suite and documentation. It also ran local checks, assisted with translation, compiled the evidence tables and drafted the weekly reports. WR01–WR09 were reconstructed in Week 10 from the available project files. Their original submission dates and individual authorship are unverified. WR10 preserves the Week 10 measurements. Current v2 verification is indexed in docs/verification.md.

The team remains responsible for reviewing the code, checking the evidence and confirming individual contributions before submission. Automated checks do not establish participant outcomes or peer approval. No signed review minutes, historical CI runs or release statistics are claimed.

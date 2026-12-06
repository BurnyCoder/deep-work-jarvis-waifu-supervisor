# Independent fact-check and citation audit

6 December 2026 | Deep Work | Windows 11 | Europe/Berlin

Author: Libor "Burny" Burian, Hypercurious Lab (`burian.lib@gmail.com`).

Repository: `BurnyCoder/deep-work-jarvis-waifu-supervisor`. Baseline: `b5d4f54`
on `master`; implementation branch: `feat/independent-fact-check-2026-12-06`.

## Scope and methodology

This is an independent, CPU-only factual accuracy and citation audit of
`README.md`, `AGENTS.md`, `CLAUDE.md`, `.env.example`, `Start Deep Work.bat`,
`pyproject.toml`, `uv.lock`, `.gitignore`, `.gitattributes`, `main.py`, all
files under `deepwork/`, `docs/`, `scripts/`, `tests/`, `reports/README.md`,
`reports/2026-10-13-gpt-6-luna.md` (with its PDF), and all 21 visual assets
under `docs/assets/`.

To keep the audit independent, the prior audit record
(`reports/2026-10-22-independent-fact-check.md` and `.pdf`) was not read during
evidence collection and remains preserved in `reports/README.md`. Every claim
was checked directly against executable code, focused and full automated tests,
local runtime evidence files cited by `reports/2026-10-13-gpt-6-luna.md`,
direct visual and binary inspection of all 21 images, and live primary upstream
documentation retrieved on 6 December 2026. No GPU, UAC elevation, hosts-file
edit, process kill, live OpenAI API request, or audio playback was executed.

## Automated baseline and local evidence checks

Before editing, the hardware/network/admin-free suite passed on Python 3.13.14
and Node.js v24.22.1:

| Check | Scope | Result |
|---|---|---|
| `uv lock --check` | Lockfile/metadata sync (`uv.lock`, `pyproject.toml`) | Passed (exit 0) |
| `uv run python main.py --help` | CLI flags and lazy import boundary | Passed (exit 0) |
| `uv run pytest` | 20 Python test modules using fakes/temp dirs | 279 passed |
| `node --test tests/dashboard.test.cjs` | Browser DOM/polling regressions (post-fix: 15 tests) | 13 passed pre-fix; 15 passed post-fix |
| Internal link and anchor checker | 13 non-audit Markdown files | 0 broken links or anchors |
| External URL and fragment checker | 145 unique external base URLs across tracked files | 0 HTTP 404/5xx; 5 bot-403 verified via web search; 3 broken/shifted anchors and 9 redirects/unofficial URLs found and fixed |

Local untracked evidence cited in
[2026-10-13-gpt-6-luna.md](2026-10-13-gpt-6-luna.md) was independently
cross-checked on disk:

- Test logs (`logs/luna_focused_20261013_203731.log`, `203759.log`,
  `logs/luna_full_20261013_203822.log`) confirm the initial nonexistent
  `tests/test_messages.py` invocation, 44 focused passes in 8.27 s, and 251
  full passes in 5.98 s.
- Runtime logs (`logs/deepwork_20261013_203822.log`, `204040.log`) contain 0
  `ERROR` records and match the documented smoke, two-capture rolling window
  `(2/5)`, agent-watch, text-feedback, and Speech API timings.
- All five saved `results/llm/20261013_*.json` exchanges match `model=gpt-6-luna`,
  `reasoning.effort=xhigh`, `status=completed`, `error=null`, `detail=original`
  (productivity vision) / `detail=low` (agent watch), file references without
  base64 duplication, and `960 x 1896` stitched capture JPEGs.
- Git history confirms baseline `a78a575` on `master` and migration commit
  `03319f0` (PR #25) containing no dependency or `uv.lock` edits.

## Findings and corrections

| Surface | Independent finding | Correction applied |
|---|---|---|
| `deepwork/webui/static/dashboard.js` | `summarizeLoopResult()` masked `enforcer` `status: "enforcement_failed"` behind `"No process termination requests succeeded."` when `killed_processes` was empty, and `createRuntimeRow()` ignored caught `last_result.error` fields (`enforcement_failed`, `capture_failed`). | Added TDD regressions in `tests/dashboard.test.cjs` (observed red, then green); surfaced `Enforcement Failed` explicitly and displayed `loop.last_error` or `loop.last_result.error`. |
| `deepwork/webui/static/dashboard.js` and `docs/assets/walkthrough/agent-watcher*.png` | Agentic-idle copy read `"task website policy applies."`, understating `SessionState.effective_blocklist()` (`deepwork/state.py`), which permits both permanent task and active temporary goal website groups. | Updated copy to `"task and active goal website policy applies."`, added a JS regression test, and regenerated walkthrough PNGs via CPU-only Edge (`--disable-gpu`). |
| `deepwork/webui/templates/index.html` | Temporary goal picker help text stated activity must serve `"the stated goal"`, omitting the session-topic requirement enforced in `deepwork/monitoring/analyzer.py`. | Updated help text to require serving `"both the session topic and the stated goal"`. |
| `scripts/walkthrough/session.py` | `DemoSession.watcher()` recorded `"busy"` instead of `Scheduler._finish_agent_watch_tick()`'s `"working"` (plus `changed`), and `DemoSession.verdict()` omitted `model_status` and `verdict_ts`. | Aligned both helper payloads with `deepwork/scheduler.py`. |
| `docs/assets/dashboard-policy.png` | Checked-in file had JPEG bytes (`ffd8ffe0`, 2538 x 1176) under a `.png` filename. | Re-saved losslessly from decoded pixels as a verified PNG (`89504e47`, 2538 x 1176) at the same path without altering visual content. |
| `CLAUDE.md` | Linked to broken anchor `code.claude.com/docs/en/memory#agentsmd` and described `@AGENTS.md` as `"this Windows-friendly pattern"` rather than current live docs. | Updated prose and linked live `#agents-md` and `#import-additional-files` anchors. |
| `docs/verification.md`, `reports/2026-10-13-gpt-6-luna.md`, `deepwork/monitoring/analyzer.py`, `deepwork/feedback/messages.py` | OpenAI's `/guides/latest-model` moved to GPT-6.2 Astra and prefixed heading IDs with `gpt-6.2-astra-*`, breaking `#update-api-and-model-parameters` and `#prompting-best-practices`. | Linked prompting comments to stable `/guides/prompt-engineering` anchors and migration links to `/guides/latest-model`; re-rendered the 2026-10-13 PDF. |
| `README.md`, `.env.example`, `deepwork/config.py`, `docs/troubleshooting.md` | Linked `python-dotenv` to `bbc2.github.io/python-dotenv/` instead of the upstream repository's canonical `saurabh-kumar.com/python-dotenv/`; RFC 4180 link redirected to `/info/rfc4180/`. | Updated to `saurabh-kumar.com/python-dotenv/` and direct `rfc-editor.org/rfc/rfc4180.html#section-2`; canonicalized 7 redirected MDN/Pydantic URLs. |
| `README.md`, `.env.example`, `deepwork/config.py`, `docs/privacy-and-data.md`, `docs/troubleshooting.md` | `gpt-4o-mini-tts` is scheduled for shutdown 6 January 2027, and OpenAI's documented replacement (`gpt-realtime-2.1-mini`) uses the Realtime API rather than `/v1/audio/speech`. | Added explicit workflow-change note and `#voice-options` citation for the 13 built-in voices so users do not expect a drop-in `TTS_MODEL` swap. |
| `README.md` Mermaid diagram | Omitted the `State -> Feedback` path for session start, breaks, goal-access transitions, and verdict corrections. | Added the `State -> Feedback` edge labeled `"gated transitions & corrections"` while preserving all existing nodes and edges. |
| `AGENTS.md` | Stated a goal request gated on `"failed enforcement or event durability"` may be overtaken; in `deepwork/state.py`, requests waiting solely on JSONL durability stay in FIFO order behind `_enforced_goal_access_feedback` and cannot be overtaken. | Narrowed wording to policy-gated requests (failed enforcement or BREAK-suspended goal starts), matching `docs/architecture.md`. |
| `docs/user-guide.md`, `docs/verdict-corrections.md`, `docs/privacy-and-data.md`, `AGENTS.md` | Omitted idle-to-busy `agent_running` speech, used `"after"` instead of `"at or after"` for break expiry (`>=`), omitted `verdict_ts` in `monitor.last_result`, and did not note that `SessionState.context_summary()` reads effective `productive` labels for later text-feedback prompts. | Updated all four documents for exact code alignment while confirming vision analyzer prompts never read corrections. |
| `docs/architecture.md`, `deepwork/monitoring/screen_capture.py`, package `__init__.py` files | Still used `"all monitors"` / `"physical monitors"` instead of `"monitors enumerated by mss"`, and package `__init__.py` headers omitted newer modules (`access_policy`, `llm_output`, `runtime_status`, `goal_access`, `status`, `server`). | Harmonized capture wording with `mss` indexing docs and updated `__init__.py` module lists; added primary citations across docs. |

## Verification limits

This audit did not exercise:

- Real Windows hosts-file writes, UAC elevation, Microsoft Defender prompts,
  DNS-cache flushing, or browser DoH bypass behavior.
- Real process termination via `psutil` against live Discord, Telegram, or Steam
  processes.
- Physical monitor enumeration via `mss`, DirectShow camera index `0` capture
  via OpenCV, or audible Windows SAPI5 / `winsound` playback.
- Live OpenAI API calls (Responses vision/text or Speech TTS) or GPU execution.

Automated unit tests and CPU-only Playwright dashboard rendering establish
internal contract agreement, UI rendering, and link/asset validity within those
boundaries, not runtime guarantees on every Windows machine or future OpenAI
API change.

## Sources

- [OpenAI GPT-6 Luna model reference](https://developers.openai.com/api/docs/models/gpt-6-luna): model ID, description, modalities, structured outputs, and reasoning effort levels (checked 6 December 2026).
- [OpenAI API deprecations](https://developers.openai.com/api/docs/deprecations): `gpt-4o-mini-tts` deprecated 1 October 2026, shutdown 6 January 2027, replacement `gpt-realtime-2.1-mini` via Realtime API (checked 6 December 2026).
- [OpenAI text-to-speech guide](https://developers.openai.com/api/docs/guides/text-to-speech#voice-options): 13 built-in voices, AI-voice disclosure requirement, and `/v1/audio/speech` incompatibility with `gpt-realtime-2.1-mini` (checked 6 December 2026).
- [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data#storage-requirements-and-retention-controls-per-endpoint): `/v1/responses` and `/v1/audio/speech` training default, 30-day abuse monitoring, and at-least-30-day default Responses application state retention (checked 6 December 2026).
- [OpenAI images and vision](https://developers.openai.com/api/docs/guides/images-vision#model-sizing-behavior): `detail` options and confirmation that the sizing table still does not explicitly list `gpt-6-luna` (checked 6 December 2026).
- [OpenAI prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering#prompting-best-practices-for-the-latest-model) and [latest-model guide](https://developers.openai.com/api/docs/guides/latest-model): stable prompting anchors and shifted GPT-6.2 Astra heading IDs (checked 6 December 2026).
- [OpenAI Help: ChatGPT and API billing](https://help.openai.com/en/articles/9039756): separate billing systems (checked 6 December 2026).
- [Claude Code project memory](https://code.claude.com/docs/en/memory#agents-md) and [file imports](https://code.claude.com/docs/en/memory#import-additional-files): native `AGENTS.md` reading and `@path` imports (checked 6 December 2026).
- [python-dotenv documentation](https://saurabh-kumar.com/python-dotenv/#file-format): canonical site linked from `github.com/theskumar/python-dotenv` (checked 6 December 2026).
- [RFC 4180, section 2](https://www.rfc-editor.org/rfc/rfc4180.html#section-2) and [RFC 9110, section 15.5.10 (409 Conflict)](https://www.rfc-editor.org/rfc/rfc9110.html#name-409-conflict): direct HTML specification links (checked 6 December 2026).
- [Node.js previous releases](https://nodejs.org/en/about/previous-releases) and [`node:test` runner](https://nodejs.org/api/test.html): Node.js 20 EOL (April 2026) and built-in test runner (checked 6 December 2026).
- [Microsoft DNS troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/windows-client/networking/troubleshoot-dns-client-resolution-issues#scenario-2-theres-an-entry-for-the-domain-name-in-the-hosts-file), [Defender HostsFileHijack](https://www.microsoft.com/en-us/wdsi/threats/malware-encyclopedia-description?Name=SettingsModifier%3AWin32%2FHostsFileHijack), and [Chromium net/dns README](https://chromium.googlesource.com/chromium/src/+/main/net/dns/README.md): hosts lookup order, remediation behavior, and resolver caveats (checked 6 December 2026).
- [Werkzeug 3.1.8 serving.py](https://github.com/pallets/werkzeug/blob/3.1.8/src/werkzeug/serving.py), [psutil 7.2](https://psutil.io/7.2/), [python-mss API](https://python-mss.readthedocs.io/stable/api.html), [pyttsx3 engine factory](https://pyttsx3.readthedocs.io/en/latest/engine.html#the-engine-factory), and [Pydantic validation docs](https://pydantic.dev/docs/validation/latest/concepts/models/): pinned dependency verification (checked 6 December 2026).

---

*AI authorship disclosure: Antigravity executed this independent audit, implemented the approved repository fixes, and drafted this report from the user's specification. Human review, cleanup, and any subsequent rewriting are in progress.*

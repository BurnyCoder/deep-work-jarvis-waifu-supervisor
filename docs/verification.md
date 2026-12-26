# Verification guide

Use the smallest verification path that can observe the changed behavior, then
run the complete automated suite. Hardware-free tests are not an end-to-end
claim, `--smoke` is not a dashboard or enforcement test, and `--dry-hosts` is
not a harmless simulation after a session starts.

## Verification levels

| Command | What it exercises | What it does not prove |
|---|---|---|
| `uv run python main.py --help` | CLI parsing/import boundary | Configuration, UAC, app wiring, hardware, API, server, or enforcement |
| `uv run pytest` | Fake/injected state, policy, storage, scheduler, Flask, startup, and adapter contracts using temporary paths | Real Windows hosts permissions, Defender, physical capture devices, network/model behavior, browser integration, or audible playback |
| `uv run python main.py --smoke` | One real screen/webcam composite, persistence, one first-capture productivity request, accepted verdict path, and queued speech | Flask, readiness/browser opening, scheduler-loop cadence, real hosts writes, app killing, agent watching, or rolling comparison from capture two |
| `uv run python main.py --dry-hosts` | Full dashboard and scheduler with hosts apply/clear replaced by logging. A connected extension still enforces browser rules | Real hosts-file writes, DNS cache behavior, UAC, or hosts-based blocking |
| `uv run python main.py` | Full local runtime, including UAC, hosts enforcement, app killing, capture/API/TTS, and UI | Behavior on every Windows/device/network/model combination; inspect evidence rather than calling one run flawless |
| `Start Deep Work.bat` | Launcher elevation and readiness-gated browser flow | Any behavior not reached after the dashboard loads |

After Start, `--dry-hosts` still kills configured apps, captures and uploads
monitor/webcam images, makes API calls, writes artifacts, and plays speech.
`--smoke` also uploads a real capture and can call text generation and OpenAI
speech depending on the verdict and `TTS_ENGINE`.

## Reproducible automated baseline

From a fresh clone on Windows:

~~~powershell
uv sync --locked
uv lock --check
uv run pytest
node --test tests/dashboard.test.cjs tests/browser-extension.test.cjs
uv run python main.py --help
~~~

`uv sync --locked` creates the repository-local `.venv` from `uv.lock` and
refuses to update an inconsistent lock. `uv lock --check` checks that project
metadata and the lock agree without modifying either; see uv's
[locking and syncing documentation](https://docs.astral.sh/uv/concepts/projects/sync/).

The JavaScript regression command needs [Node.js](https://nodejs.org/en/download)
22 or later (Node.js 20 reached EOL in April 2026; see
[Node.js previous releases](https://nodejs.org/en/about/previous-releases)),
only for development verification. It uses the built-in
[test runner](https://nodejs.org/api/test.html) and small DOM stubs, without npm
packages. Install Node separately if absent; `uv sync` installs Python packages
only. These tests exercise rendered status, checkbox edits, and polling timers;
they do not establish browser layout or real enforcement.

The full pytest suite should make no administrator, OpenAI, hardware, browser,
or audio request. It injects collaborators or uses temporary files around
those boundaries. A failure must be investigated rather than papered over by
running only a narrower selection.

## Browser extension

The [isolated check](../scripts/verify_extension.py) loads the unpacked
extension in [Playwright Chromium](https://playwright.dev/python/docs/chrome-extensions)
with a temporary profile. Use the first command once if the matching browser
is missing.

```powershell
uv run --locked --with playwright==1.65.3 playwright install chromium
uv run --locked --with playwright==1.65.3 python -m scripts.verify_extension
```

The test uses the real Flask forms on an ephemeral port with temporary
storage, dry hosts and no scheduler, OpenAI or speech worker. It checks
Chromium's rule matches for both allowed and blocked URLs, direct navigation
failures, an already-open synthetic feed, in-page navigation, a temporary
grant, Disable and policy-server shutdown. It makes no assertions about
signed-in page content or a user's installed profile.

For a profile check, follow the [installation steps](user-guide.md#feed-blocking-in-chrome-and-edge).
Confirm the connected message in OFF before starting a session. If running
the real app after Start, observe the safety precautions below.

## Documentation-only reconciliation

Documentation changes still need the reproducible baseline above because
imports, lock metadata, command names, and test counts are documentation
claims. When source comments in state or logging are also touched, run the
focused checks before the full suite:

```powershell
uv run pytest tests/test_state.py tests/test_logging_setup.py
uv run pytest
git diff --check
git check-ignore -v .env logs/ results/
```

Review the rendered README on GitHub, including its Mermaid graph, tables,
admonition, and walkthrough images. Follow every changed relative link and
heading anchor. Compare each setup/default/runtime statement with executable
code, focused tests, `.env.example`, `pyproject.toml`, and `uv.lock`; compare
external service or library claims with current primary documentation.

### Regenerate the README walkthrough

With Microsoft Edge installed on Windows, run this command from the repository root:

```powershell
uv run --locked --with playwright==1.65.3 python -m scripts.walkthrough
```

The command runs the dashboard on a temporary loopback port, submits its forms
in a fresh Edge profile, and checks session state through `/status`. It uses
a fixed example clock, temporary storage, a dry hosts backend, scripted monitor
and watcher observations, and no scheduler or speech worker. The CSV comparison
runs both parsers locally. All work content is fictional. Only the finished
desktop and phone PNGs are copied to `docs/assets/walkthrough/`.
[Playwright screenshots](https://playwright.dev/python/docs/screenshots) ·
[Microsoft Edge browser channel](https://playwright.dev/python/docs/browsers#google-chrome--microsoft-edge)

The same command then writes the README summary media to
`docs/assets/overview/`: the X card and poster (`overview.py`, which reads
every configuration value and count from `.env.example` and the access catalog) and the animated tour
(`tour.py`, built from the desktop PNGs). Either can be rebuilt alone without
re-running the dashboard:

```powershell
uv run python -m scripts.walkthrough.tour
uv run --locked --with playwright==1.65.3 python -m scripts.walkthrough.overview
```

Open both PNGs and step through the GIF frames. `tests/test_readme_contract.py`
checks that each file loads and is referenced by the README.

Open the rendered [README walkthrough](../README.md#a-session-from-start-to-finish)
at a desktop and a phone width. Check that the selected controls, input fields,
evidence text, and original and corrected labels can all be read. The phone
versions stack each comparison vertically. The historical OFF screenshot under
**Shutdown and recovery** comes from an earlier verification fixture.

## Focused automated matrix

Run a focused test first while developing, then run `uv run pytest` before
handoff.

| Area | Focused command |
|---|---|
| Configuration, catalog, and presets | `uv run pytest tests/test_config.py tests/test_access_policy.py` |
| Hosts and exact-name process adapters | `uv run pytest tests/test_hosts_blocker.py tests/test_app_killer.py` |
| Capture conversion, stitching, and analyzer requests | `uv run pytest tests/test_capture_stitch.py tests/test_analyzer.py` |
| Message generation and speech queue | `uv run pytest tests/test_feedback.py` |
| State, accounting, and concurrency | `uv run pytest tests/test_state.py` |
| Scheduler loops, context changes, expiry, and retry | `uv run pytest tests/test_scheduler.py tests/test_runtime_status.py` |
| Flask routes and status contract | `uv run pytest tests/test_webui.py` |
| Shared picker and safe rendering | `uv run pytest tests/test_unified_picker_ui.py` |
| Dashboard state and polling behavior | `node --test tests/dashboard.test.cjs` |
| Feed and Wikipedia filters, pairing and cleanup | `node --test tests/browser-extension.test.cjs` |
| Startup, CLI, launcher, and browser readiness | `uv run pytest tests/test_main.py tests/test_launcher.py tests/test_webui_server.py` |
| Logging, returned refusals, and artifacts | `uv run pytest tests/test_logging_setup.py tests/test_llm_output.py tests/test_storage.py` |

The fake-blocker tests—not a manual UI run—cover a failed hosts reconciliation,
HTTP 503 on affected mutating routes, `reconciliation_pending`, and the
enforcer applying only the newest policy on retry. Storage/scheduler/web tests
similarly cover ordered JSONL retry and feedback gating without inducing a real
disk failure.

For a behavior change, preserve the repository's TDD order:

1. Add or adjust the focused test and observe the intended failure.
2. Implement the smallest behavior change.
3. Rerun the focused test.
4. Run the complete suite.
5. Exercise the affected real path below when it crosses an OS, hardware,
   browser, network, model, or speech boundary.

## Prepare a manual run

Manual checks can expose sensitive data and abruptly terminate applications.

1. Use a non-sensitive desktop and API project. Close secrets and private
   content on every monitor and decide whether camera index `0` may be captured.
2. Save work and close Discord, Telegram, and Steam unless the test explicitly
   needs one. The app killer uses abrupt termination.
3. Stop every other Deep Work instance. Hosts and state files have no
   cross-process lock.
4. Back up the Windows hosts file before a real enforcement check and inspect
   any existing Deep Work markers. Follow
   [stale-fence recovery](troubleshooting.md#a-stale-hosts-block-remains-after-exit)
   before real mode if the markers are unpaired.
5. Record temporary `.env` values. Use positive intervals; nonpositive values
   are not safely range-validated.
6. Know where evidence will appear:
   `logs/`, `results/captures/`, `results/llm/`,
   `results/sessions/`, `results/state.json`, and `/status`.
7. Read [Privacy, data, and cost](privacy-and-data.md). Neither
   `--dry-hosts` nor `--smoke` is a privacy-safe mode.

## Dashboard readiness

Choose an unused, non-default `UI_PORT` and run without starting a session:

~~~powershell
uv run python main.py --dry-hosts --open-browser
~~~

Confirm:

1. Exactly one tab opens at the configured loopback port without a manual
   refresh or a connection-refused page.
2. The terminal and newest log show this order:

   ~~~text
   control panel listening: http://127.0.0.1:<UI_PORT>
   waiting for dashboard readiness: http://127.0.0.1:<UI_PORT>/status
   dashboard ready: ... returned HTTP 200
   opened control panel in the default browser: ...
   ~~~

3. A direct terminal run without `--open-browser` opens no tab and the logged
   URL works manually.
4. Ctrl+C stops the server. A readiness or browser-launch failure should log
   the manual URL without stopping a successfully bound server.

The focused automated server tests cover bind failure, retry, timeout,
cancellation, false/raising browser integration, and final socket closure.
The detailed sequence lives in [Dashboard startup](startup.md).

## Real one-capture pipeline

`--smoke` is the shortest real capture/API check:

~~~powershell
uv run python main.py --smoke
~~~

Before running it, make every monitor and the camera safe to upload. Then
confirm:

1. The terminal and newest log show monitor count, camera success or a
   non-fatal failed-read warning, capture persistence, progress-window
   `(1/N)`, the complete prompt, structured output, and one speech queue entry.
2. The newest `results/captures/*.jpg` is a 960-pixel-wide labeled composite
   containing every expected panel and no unexpected sensitive content.
3. The newest `results/llm/*_vision.json` contains the complete first-capture
   prompt, a capture-file reference rather than base64, `detail="original"`,
   and the full successful response.
4. The prompt uses topic `smoke test`, no task or goal groups, and the
   single-capture rule. Its reason may affirm current engagement but must not
   invent chronological progress.
5. The run starts no listening server, scheduler-loop threads, real hosts
   writes, app kill sweep, agent-watch tick, `session_start` event, or
   good-luck message.
6. Registered shutdown still performs a dry reconciliation and persists
   `smoke test` in previous-topic state.

If the verdict calls for a nudge or 30-minute praise, a text-message exchange
can also appear. With `TTS_ENGINE=openai`, an utterance becomes a Speech API
call; with pyttsx3 only synthesis/playback is local.

## Model-migration checks

Use these checks whenever changing the text/image models. They make real API
requests, upload the captured screens and any successful webcam frame, and can
play speech. They are separate from the hardware/network-free tests above.

1. Verify the exact target ID and supported reasoning levels against the
   [OpenAI model catalog](https://developers.openai.com/api/docs/models), then
   follow OpenAI's [latest-model migration guidance](https://developers.openai.com/api/docs/guides/latest-model).
   Check all three model settings in defaults, `.env.example`, and the local
   `.env`; preserve independently configured reasoning and speech settings.
   Existing process environment values take precedence over `.env`.
2. Update the existing default assertions first and confirm they fail against
   the old defaults. After the migration, run
   `uv run pytest tests/test_config.py tests/test_main.py tests/test_analyzer.py tests/test_feedback.py -q`,
   the full suite, and `uv lock --check`.
3. Run the real one-capture smoke command above. An exit code alone is not
   sufficient: inspect the successful vision exchange and speech/error logs.
4. Exercise two same-context captures, one agent-watch request, and one text
   request with the existing collaborators. For a bounded check without
   starting the scheduler loops, run this from the repository root after smoke
   has exited:

   ~~~powershell
   @'
   # Reuse the normal wiring, logging, and cleanup; no alternate API client.
   import logging  # Record check outcomes beside the complete runtime prompts.
   from pathlib import Path  # Resolve the existing cwd-relative log directory.
   from deepwork.blocking.hosts_blocker import DryRunBlocker  # Log hosts cleanup.
   from deepwork.config import load_config_from_dotenv  # Use local overrides.
   from deepwork.logging_setup import setup_logging  # File and terminal logs.
   from main import build_app_objects, shutdown_runtime  # Production wiring.
   cfg = load_config_from_dotenv()  # Never print the credential-bearing config.
   setup_logging(Path("logs"))  # Start a timestamped migration run log.
   blocker = DryRunBlocker()  # This direct check never writes real hosts entries.
   scheduler, _, (state, store, speech) = build_app_objects(cfg, blocker)  # Wire once.
   try:
       state.start_session("Verify the Deep Work model migration")  # One context.
       for index in range(2):  # Keep the session unchanged across both captures.
           result = scheduler._monitor_tick()  # Capture, parse, record, and speak.
           logging.info("migration monitor %s: %s", index + 1, result)  # Evidence.
           assert result["status"] in {"productive", "unproductive"}  # Accepted.
           speech.wait_idle(timeout=180)  # Allow a bounded wait for slow speech.
           assert speech._q.unfinished_tasks == 0  # Detect an incomplete wait.
       capture = max((store.root / "captures").glob("*.jpg"))  # Latest saved image.
       verdict = scheduler.agent_checker.check(capture)  # Low-detail live parse.
       logging.info("migration agent verdict: %s", verdict)  # Preserve evidence.
       text = scheduler.messages.generate("good_luck", topic=state.topic,
                                          session_context=state.context_summary())
       assert text.strip()  # The feedback workload must return nonempty speech text.
   finally:
       shutdown_runtime(scheduler, state, blocker, store, speech)  # Normal cleanup.
   '@ | uv run python -
   ~~~

   The direct check starts no server or enforcer loop and performs no app-kill
   sweep. It captures twice immediately after the preceding request/speech
   completes, rather than proving the normal five-minute cadence. It persists
   its verification topic through the normal shutdown path. Keep other app
   instances stopped while running it.
5. Inspect the saved request and response models, effective reasoning settings,
   nonempty parsed outputs, and matching logs. Require a single-capture request
   and a two-capture `COMPARISON (2/5)` request with `detail="original"`, an
   agent-watch exchange with `detail="low"`, and a text exchange. If using a
   nondefault window, substitute its size in the comparison header. Confirm
   chronological capture references and the full successful Responses objects
   are persisted. The current image-sizing table does not explicitly list
   GPT-6 Luna; record live compatibility separately from documented sizing
   guarantees. Never silently lower image detail to make a migration pass.
6. Record measured outcomes, failures, fixes, source links, and untested limits
   in a dated report under `reports/`, with its PDF and aggregate index. Keep
   screenshots, session context, credentials, and raw exchanges in ignored
   runtime directories, outside the committed report.

## Rolling productivity comparison

Smoke cannot test this branch. Use a normal dashboard session with a positive
short test interval, for example:

~~~dotenv
CAPTURE_INTERVAL_S=60
PROGRESS_WINDOW_CAPTURES=5
~~~

Run `uv run python main.py --dry-hosts`, start one session, and keep its topic,
task groups, goal access, mode, and agent state unchanged through two
successful monitor ticks. Close configured distraction apps first because the
real app killer remains active.

Inspect the second successful `*_vision.json` and confirm:

- the header says `COMPARISON (2/5)`;
- two capture references appear oldest first;
- each image uses `detail="original"`;
- corresponding monitor/webcam panels are compared using evidence relevant to
  the stated task;
- playback bars, clocks, cursors, webcam lighting, and unrelated animation are
  not treated as work progress;
- the second accepted verdict credits
  `max(1, CAPTURE_INTERVAL_S // 60)` minutes, not the whole rolling window.

A context change during capture should avoid persistence/model work for that
capture. A context change during save or inference can leave local/OpenAI
artifacts but must return `context_changed` without accepting a verdict,
event, or speech. A failed analysis may remain in the analyzer window; for a
deterministic two-capture inspection, ensure both requests succeeded.

Restore normal `.env` values after the check.

## Session, access, break, and status flow

Use `--dry-hosts` for state/UI behavior, while remembering that app enforcement
and capture/API/TTS remain real after Start.

1. Confirm Start, temporary goal access and Break render the same 17 ordered
   choices. Discord has **Web + App**, Telegram and Steam have **App**, and
   the GitHub and Hugging Face feeds have **Web via extension**. Wikipedia
   and the remaining website choices have **Web**.
2. Start a session with one-off `discord` and `telegram` access. If a
   `projects.json` preset is being tested, choose it too.
3. Inspect `/status`. `work_access.selected_groups` should show the one-off
   choices; `allowed_groups` should show the preset union;
   `allowed_sites` should include Discord but not Telegram; `allowed_apps`
   should include both.
4. Start a timed goal grant for one web and one app group. Confirm mode stays
   ON, monitoring continues unless agent-busy mode pauses it, social allowance is unchanged, countdown fields
   are present, and start/end events retain the complete goal and canonical
   plus derived access arrays.
5. Start a BREAK with a different group. Confirm permanent task groups remain
   allowed, the whole goal grant reports `suspended: true`, goal-only app
   permission disappears, break-only permission appears, monitoring pauses,
   and the goal's wall-clock timer continues.
6. End the break before the goal expires. Confirm only break permission is
   removed and the unexpired goal resumes. Let a separate grant expire and
   confirm the first later enforcer tick closes it.
7. For a positive `social_media` break, confirm the full requested duration is
   reserved at start. Manual stop charges each started minute and refunds the
   rest; natural expiry keeps the full reservation. Use valid dashboard values:
   purpose, 1–240 minutes, and exact `away` or `social_media`.
8. Submit the wrong Disable phrase and confirm HTTP 403/state remains active.
   Submit `I will not stop cool deepwork session` and confirm state becomes OFF.
   The dashboard input does not display the phrase. Repeat Disable and confirm
   the completed session's duration stays fixed.

The automated route suite, rather than forged manual input, is the canonical
check for strict `allowed_groups` rejection, legacy-field rejection,
idempotency, malformed goal forms, and concurrency. The current incomplete
server validation for break duration/kind/purpose is a documented limitation,
not an acceptance target.

At each step check that `/status` is JSON-safe, additive, and served with
`Cache-Control: no-store`. LLM text must remain escaped/text-rendered.

## Real Windows enforcement

This phase requires UAC and can disrupt browsing and applications:

~~~powershell
uv run python main.py --open-browser
~~~

After Start:

1. Inspect `C:\Windows\System32\drivers\etc\hosts`. It should contain one paired
   Deep Work fence. Unpermitted configured domains should have both
   `127.0.0.1` and `::1` lines; a permitted website group should be omitted.
2. Run `ipconfig /flushdns`, then use
   `[System.Net.Dns]::GetHostAddresses("reddit.com")` (substituting the
   unpermitted configured hostname under test) and the actual browser.
   Browser-specific secure DNS and caches can bypass the Windows resolver, so
   record both results.
3. With saved work and disposable app state, confirm an unpermitted configured
   process is terminated on an enforcer tick and a task-permitted process is
   spared. Exact-name matching does not cover renamed or protected processes.
4. Exercise an overlapping task/goal/break group and confirm ending one scope
   removes only that scope's permission.
5. Watch `enforcement.reconciliation_pending`. Treat a true value as desired
   state awaiting a successful hosts write, not confirmation of enforcement.
6. Disable from an active state and confirm the paired fence is removed.
7. Use Ctrl+C, wait for exit, inspect the hosts file again, and run
   `ipconfig /flushdns` if recovery is needed.

Do not create a real hosts failure merely to test retry semantics; injected
automated tests cover that path safely. If Defender reports a modification,
follow [Troubleshooting](troubleshooting.md#microsoft-defender-reports-a-hosts-file-change)
instead of adding a broad exclusion.

## Agentic watcher

In an ON session, enable agentic mode while a visibly active AI coding agent is
working, then allow the watcher to observe both working and idle states.

Confirm:

- busy opens the website blocklist and pauses productivity monitoring;
- busy does not grant app permission, so unpermitted configured apps remain
  kill targets;
- the transition event and acknowledgement use the watcher's concrete reason;
- idle restores the latest task/goal website policy;
- unchanged watcher verdicts do not append duplicate transition events.

The watcher checks eligibility before capture but has no post-inference
revision check. A simultaneous session, mode, or agentic transition can publish
a stale watcher result. Avoid concurrent clicks during the manual observation;
the limitation remains covered in documentation rather than hidden by a
best-case run.

## Verdict corrections

Exercise reverse, restore, duplicate, stale identity/revision, correction
during BREAK, correction after break completion, JSONL durability gating,
neutral acknowledgement, and suppression of original feedback still generating
before speech enqueue. Already queued or playing speech is not canceled.

The complete HTTP, audit, accounting, privacy, and manual procedure is in
[Latest productivity-verdict corrections](verdict-corrections.md). A correction
changes effective history/accounting only; it is not analyzer retraining and
must not create a new vision request.

## Evidence review and acceptance

For any affected real path, inspect:

- the newest terminal and timestamped file log for complete prompts, semantic
  outputs, ordering, and exceptions;
- each relevant stitched capture for expected panels and privacy;
- successful `results/llm` request/response objects for model, reasoning,
  prompt, image detail/reference order, and full response;
- session JSONL for canonical event order and complete payloads;
- `results/state.json` only for allowance/topic persistence;
- `/status` for loop phase/result/error, countdowns, effective policy, and
  current verdict identity.

Acceptance requires observed output to agree with the prompt and documented
flow. Model judgments remain probabilistic and should not be described as
ground truth. Record the OS version, device availability, model overrides,
temporary intervals, and any untested boundary when reporting results.

Finish with one bounded review covering correctness, security, privacy,
maintainability, tests, reliability, architecture, and unsupported
documentation claims. Do not repeat review loops unless a serious issue is
found.

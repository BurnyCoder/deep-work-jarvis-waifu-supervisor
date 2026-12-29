# Deep Work: Windows Productivity Enforcement

Deep Work is a personal Windows 11 focus app. During a session it can block
configured websites through the Windows hosts file, abruptly terminate named
distraction apps, capture the monitors enumerated by mss plus camera index `0` when readable,
ask OpenAI vision models whether the visible work matches the stated task, and
speak feedback. A loopback-only Flask dashboard controls the session and shows
the current policy, timers, scheduler health, and accepted verdict history.

Wikipedia is on the default block list. The [Chrome or Edge extension](docs/user-guide.md#feed-blocking-in-chrome-and-edge)
also blocks the GitHub and Hugging Face feeds while keeping repositories,
models and datasets available. Each has its own access checkbox.

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/live-session-phone.png">
  <img src="docs/assets/walkthrough/live-session.png" alt="Live session is ON for the CSV importer. Monitoring is active and both completed checks are productive.">
</picture>

Ten minutes into the example session, two checks have been credited toward a
productive streak. The screenshots use the real dashboard with a staged task,
scripted verdicts, and an isolated clock. [Jump to installation](#install-and-set-up).

> [!CAUTION]
> This project handles highly sensitive screen, webcam, task, and model-output
> data. It also edits the hosts file and kills matching processes in its real
> mode. Read [Data, privacy, and cost](#data-privacy-and-cost) and begin with
> `--dry-hosts`. This is an enforcement aid, not a security boundary, and AI
> verdicts are not ground truth.

**Contents:** [At a glance](#at-a-glance) ·
[What works](#what-works) ·
[Related tools](#how-it-differs-from-existing-tools) ·
[Features](#features) · [Technologies](#technologies) ·
[Architecture](#architecture) · [Walkthrough](#a-session-from-start-to-finish) ·
[Methodology](#methodology-and-runtime-flow) · [Install](#install-and-set-up) ·
[Run](#run-and-use-the-app) · [Configuration](#configuration) ·
[Privacy](#data-privacy-and-cost) · [Recovery](#shutdown-and-recovery) ·
[Verification](#verification) · [Roadmap](#roadmap) · [Glossary](#glossary)

## At a glance

### In plain words

You tell the app what you are working on, such as "fix the CSV importer," and
which distracting sites or apps that task genuinely needs. Everything else on
its block list stops opening. Every few minutes the app takes a picture of
your screens (and webcam, if one works) and asks an AI model whether the
picture shows you working on that task. It says the answer out loud. If the AI
gets it wrong, you can correct it with one click. Breaks, short supervised
detours, and a mode for waiting on a coding agent are built in.

### For engineers

A phase-oriented wrapper (`main.py`) wires a locked session state machine
(OFF/ON/BREAK) to three fixed-delay loops. The **enforcer** reconciles the
explicit hostnames into one marker-fenced hosts-file section and requests
termination of configured processes by exact name through psutil. The browser
extension reads a separate list of blocked groups from `/browser-policy`. The
**productivity monitor** captures each mss-enumerated monitor plus camera
index `0`, stitches 960-pixel-wide tiles into one JPEG, and sends the rolling
same-context window of at most `PROGRESS_WINDOW_CAPTURES` images, oldest first,
to the OpenAI Responses API as a Pydantic-schema structured output with
`detail="original"`. A revisioned, immutable monitoring context is checked
after capture and again atomically when the verdict is recorded, so access or
session changes cannot leak stale verdicts. Accepted verdicts carry a UUID, an
immutable model label, and a correctable effective label with JSONL audit
events. Spoken feedback goes through one FIFO speech worker, and transition and
correction messages wait until earlier session events are durable. The
**agent watcher** makes low-detail single-capture calls that pause monitoring
and open the website blocklist while a coding agent works. Details:
[Architecture](docs/architecture.md).

### Why it exists

Lyngs et al. reviewed 367 digital self-control apps and browser extensions and
organized their design features with a dual-systems model of self-regulation
([CHI 2019, arXiv:1902.00157](https://arxiv.org/abs/1902.00157)). Blockers
decide what may open, but a blocker cannot tell whether time on an allowed site
serves the task. Screen-watching AI coaches judge the screen, but the ones
checked below document no website or app blocking. Deep Work tests combining the two: block
what the task does not need, then ask a vision model whether the visible work
matches the task and, from the second capture on, whether it advanced.

<img src="docs/assets/overview/x-card.png" alt="One-image summary: Deep Work blocks configured sites and apps, checks screen and webcam captures with a vision model, and speaks a correctable verdict. It also lists what the checked evidence supports and the security limit.">

One-image summary sized for an X/Twitter post. Every configuration value and
count in it is read from `.env.example` and the access catalog by
[`scripts/walkthrough/overview.py`](scripts/walkthrough/overview.py).

## What works

There are no trained models, baselines, controls, ablations, or accuracy
benchmarks in this repository. The evidence is a live API compatibility
experiment, automated tests, and independent audits. The table lists the
results each piece of evidence supports.

| Claim | Evidence type | Outcome | Source |
|---|---|---|---|
| Productivity, agent-watch, and feedback-text requests accept the GPT-6 Luna request contracts (structured output, reasoning effort, `original` and `low` image detail) | Live API calls in one compatibility experiment (two logged runs, saved response objects) | ✅ Passed | [GPT-6 Luna report](reports/2026-10-13-gpt-6-luna.md#live-results) |
| The second rolling request contains the saved captures in chronological order with the comparison header | Inspection of the live request | ✅ Passed | [GPT-6 Luna report](reports/2026-10-13-gpt-6-luna.md#live-results) |
| State machine, corrections, scheduler, storage, and dashboard contracts hold | Automated tests with fakes, temporary files, and Flask/Node test clients (no hardware, network, or admin) | ✅ Passing | [Fact-check baseline](reports/2026-12-06-independent-fact-check.md#automated-baseline-and-local-evidence-checks) · [Verification](#verification) |

In plain words: in the runs that were checked, the requests and plumbing
worked, and the app's own rules are well covered by tests.

<img src="docs/assets/overview/poster.png" alt="Conference-style poster: problem, six-step method, four dashboard examples, evidence table, limits and privacy, related tools, and next steps.">

Poster-style overview, laid out at the 14:9 landscape ratio of
[NeurIPS 2026 main-conference posters](https://neurips.cc/Conferences/2026/PosterInstructions).

## How it differs from existing tools

| Tool | Blocks websites | Blocks or kills desktop apps | AI judges the screen | Compares captures over time | Notes |
|---|---|---|---|---|---|
| [Cold Turkey Blocker](https://getcoldturkey.com/features/) | Yes | Yes | Not documented | Not documented | Pomodoro breaks and allowances |
| [LeechBlock NG](https://www.proginosko.com/leechblock/) | Yes, by schedule or time limit | Not documented | Not documented | Not documented | Browser extension for Firefox, Chrome, Edge, and other Chromium browsers |
| [ActivityWatch](https://activitywatch.net/) | Not documented | Not documented | Not documented | Not documented | Tracks active apps and window titles; data stays local; MPL-2.0 |
| [ProctorAI](https://github.com/hex110/ProctorAI) | Not documented | Not documented | Yes: screenshots every few seconds to a multimodal model | Not documented | Takes over the screen to call out procrastination; macOS (Windows branch) |
| [Nudge](https://github.com/felipap/nudge) | Not documented | Not documented | Yes: screenshots to OpenAI by default | Not documented | Sends a notification when distracted; macOS; GPL-3.0 |
| **Deep Work** | Explicit domains via hosts, feed paths and Wikipedia via extension | Yes, exact-name process kills | Yes: screens plus webcam | Yes, up to `PROGRESS_WINDOW_CAPTURES` same-context captures | Correctable verdicts, temporary goal access, agentic mode; Windows 11 |

"Not documented" means the tool's page linked in the first column did not
state the capability when checked on 8 December 2026. Among the tools checked,
the blockers document enforcement but no AI judgment of the screen, and the AI
coaches document screen judgment but no blocking or multi-capture progress
comparison. Deep Work combines enforcement with a rolling progress comparison,
user-correctable verdicts, and context invalidation for access changes. This
is a feature comparison from public pages, not a measured comparison of
effectiveness.

## Features

- **Website and app enforcement:** explicit domains in one fenced hosts-file
  section, browser feed controls, exact-name process termination, and a group-based access catalog
  with optional [saved presets](#optional-project-presets).
- **Scoped access:** task groups for the whole session, one temporary
  goal-access grant at a time, and timed away or social breaks with a daily
  allowance ([user guide](docs/user-guide.md)).
- **Rolling productivity checks:** capture one judges current alignment; later
  captures compare task-relevant change against the stated topic and any active
  goal.
- **Spoken feedback:** the verdict reason on ordinary productive checks,
  AI-written nudges and streak-milestone praise, and transition
  acknowledgements, through OpenAI speech or offline pyttsx3. The dashboard
  discloses that the voice is AI-generated.
- **Verdict correction:** mark the latest verdict **Actually productive** or
  **Actually off track**, or restore it; the model's original label and
  explanation stay visible ([verdict corrections](docs/verdict-corrections.md)).
- **Agentic mode:** a separate watcher pauses productivity monitoring and opens
  the website blocklist while a coding agent is working.
- **Dashboard and audit trail:** a loopback dashboard with live polling and a
  JSON `/status` endpoint, uncut prompt and output logging, and local captures,
  model responses, and JSONL session events.
- **Safe ways to try it:** `--dry-hosts`, `--smoke`, `--open-browser`, a
  self-elevating launcher, and registered shutdown cleanup.

## Technologies

Exact dependency versions are locked in [`uv.lock`](uv.lock); minimums are in
[`pyproject.toml`](pyproject.toml).

| Layer | Technology | Role in Deep Work |
|---|---|---|
| Runtime and environment | Python 3.13 with [uv](https://docs.astral.sh/uv/) | Interpreter, repository-local `.venv`, locked installs |
| Dashboard | [Flask](https://flask.palletsprojects.com/en/stable/) on [Werkzeug](https://werkzeug.palletsprojects.com/en/stable/serving/) | Routes, templates, and the loopback development server |
| Models | [OpenAI Python SDK](https://github.com/openai/openai-python): [Responses API](https://developers.openai.com/api/reference/resources/responses) with [structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs) (Pydantic schemas), [Speech API](https://developers.openai.com/api/docs/guides/text-to-speech) | Vision verdicts, feedback text, and speech; defaults to [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) and `gpt-4o-mini-tts` |
| Capture | [mss](https://python-mss.readthedocs.io/stable/api.html), [OpenCV](https://pypi.org/project/opencv-python/) (DirectShow camera `0`), [Pillow](https://pillow.readthedocs.io/en/stable/) | Monitor and webcam frames, resizing, labeled stitching, JPEG files |
| Enforcement | Windows [hosts file](https://learn.microsoft.com/en-us/troubleshoot/windows-client/networking/troubleshoot-dns-client-resolution-issues#scenario-2-theres-an-entry-for-the-domain-name-in-the-hosts-file), [psutil](https://psutil.io/7.2/), `ctypes` `runas` elevation | Website blocking, process termination, UAC relaunch |
| [Browser extension](extension/manifest.json) | Manifest V3 [session rules](https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest#method-updateSessionRules) and [content scripts](https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts) | Block selected page requests and pause matching open tabs in the installed profile |
| Offline speech | [pyttsx3](https://pypi.org/project/pyttsx3/) (Windows SAPI5); [`winsound`](https://docs.python.org/3/library/winsound.html) for OpenAI WAV playback | Local synthesis and playback |
| Configuration | [python-dotenv](https://saurabh-kumar.com/python-dotenv/) | `.env` loading |
| Tests | [pytest](https://docs.pytest.org/), Node.js [`node:test`](https://nodejs.org/api/test.html) | Python and dashboard JavaScript regressions |
| Documentation tooling | [Playwright](https://playwright.dev/python/) with Microsoft Edge, [Mermaid on GitHub](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams), [ReportLab](https://docs.reportlab.com/) | README figures, diagrams, and report PDFs (not app dependencies) |

## Architecture

### Architecture and data flow

```mermaid
flowchart LR
    User["User in browser"] --> UI["Flask dashboard<br/>127.0.0.1:UI_PORT"]

    subgraph PC["Windows PC"]
        Main["main.py<br/>startup and wiring"]
        State["Locked session state"]
        Scheduler["Three fixed-delay loops"]
        Enforcer["Hosts reconciler<br/>and exact-name app killer"]
        Productive["Productivity monitor"]
        Agent["Agent watcher"]
        Capture["Shared capture path<br/>mss + camera 0 + Pillow"]
        Verdict["Accepted productivity verdict<br/>timeline + latest correction"]
        AgentState["Busy/idle transition"]
        Feedback["Durability-gated text feedback<br/>and FIFO speech"]
        Local["logs/ and results/<br/>captures · LLM JSON · session JSONL · state"]
    end

    Main --> UI
    Main --> Scheduler
    UI --> State
    State -->|"/browser-policy"| Companion["Chrome or Edge extension<br/>feeds and Wikipedia"]
    State --> Enforcer
    State --> Local
    State -->|"gated transitions & corrections"| Feedback
    Scheduler --> Enforcer
    Scheduler --> Productive
    Scheduler --> Agent
    Productive --> Capture
    Agent --> Capture
    Productive -->|"save after post-capture context check"| Local
    Agent -->|"save current JPEG"| Local
    Productive -->|"1–N chronological JPEGs + task context"| PVision["OpenAI Responses API<br/>original-detail productivity vision"]
    Agent -->|"one low-detail JPEG"| AVision["OpenAI Responses API<br/>agent activity"]
    PVision -->|"usable verdict + matching context"| Verdict
    PVision -->|"returned response, including refusal"| Local
    AVision -->|"usable verdict"| AgentState
    AVision -->|"returned response, including refusal"| Local
    Verdict --> State
    AgentState --> State
    Verdict --> Local
    AgentState --> Local
    Verdict --> Feedback
    AgentState --> Feedback
    Feedback -->|"optional context prompt"| Text["OpenAI Responses API<br/>message generation"]
    Text --> Local
    Text --> Feedback
    Feedback -->|"configured online voice"| Speech["OpenAI Speech API"]
    Feedback -->|"offline alternative"| SAPI["pyttsx3 / Windows SAPI"]
```

All application modules are under `deepwork/`; `main.py` remains the
phase-oriented composition wrapper. See [Architecture](docs/architecture.md)
for module ownership, threads, locks, and transition details.

### Session modes

```mermaid
stateDiagram-v2
    [*] --> OFF: app starts
    OFF --> ON: Start session
    ON --> BREAK: Start break
    BREAK --> ON: Stop break, expiry, or Start session
    ON --> OFF: Disable
    BREAK --> OFF: Disable
    state ON {
        [*] --> Monitoring
        Monitoring --> AgentBusy: watcher reports the agent working
        AgentBusy --> Monitoring: watcher reports idle, or agentic mode off
    }
```

ON blocks configured sites and apps except allowed groups and runs the
productivity monitor. In the agent-busy substate the website blocklist opens and
monitoring pauses, while app killing continues. BREAK keeps blocking with
task and break groups, suspends any goal grant, and pauses monitoring. Starting
a new session from ON or BREAK replaces the current one. A break expires on the
first enforcer tick at or after its end time. The full mode table is in
[Using Deep Work](docs/user-guide.md#operating-model).

### One productivity check

```mermaid
sequenceDiagram
    participant Mon as Monitor loop
    participant State as Session state
    participant Cap as Capture (mss + camera 0)
    participant Store as results/
    participant Win as Rolling analyzer
    participant AI as OpenAI Responses API
    participant Voice as Speech queue
    Mon->>State: monitoring active? read context snapshot
    Note over Mon,Win: A changed context resets the rolling window first
    Mon->>Cap: capture under the shared capture lock
    Cap-->>Mon: labeled stitched composite
    Mon->>State: same context after capture?
    alt context changed during capture
        Mon-->>Mon: context_changed, no file or API call
    else context unchanged
        Mon->>Store: save quality-80 JPEG
        Mon->>Win: add to window (at most PROGRESS_WINDOW_CAPTURES)
        Win->>AI: 1 to N JPEGs oldest first + topic, groups, goal
        AI-->>Win: productive, reason, observed
        Win->>Store: persist the returned response
        Mon->>State: record verdict only if context still matches
        alt accepted
            Mon->>Store: append verdict event to session JSONL
            Mon->>Voice: reason, or AI-written nudge or milestone text, if still uncorrected
        else context changed during model work
            Mon-->>Mon: context_changed, no verdict, event, or speech
        end
    end
```

The diagram is condensed from `Scheduler._monitor_tick()` in
[`deepwork/scheduler.py`](deepwork/scheduler.py); the
[full runtime flow](docs/architecture.md#full-runtime-flow) covers
transition feedback and the agent watcher.

## Animated tour

<img src="docs/assets/overview/session-tour.gif" alt="Looping tour of the ten walkthrough scenes: start a session, two productive checks, progress, an off-track detour, a corrected verdict, temporary YouTube access, a social break, agentic mode, and ending the session.">

The tour steps through the desktop screenshots of the walkthrough below. It is
rebuilt from them by [`scripts/walkthrough/tour.py`](scripts/walkthrough/tour.py).

## A session from start to finish

### Start with the bug report

A CSV importer turns `"Rivera, Ana",42` into three fields. Enter **Fix quoted
commas in the CSV importer**, pick the team's saved **Importer maintainers**
preset for Telegram, and check **Discord** to read the bug report. Choose
**Start session**. Both groups are available while you work.

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/start-session-phone.png">
  <img src="docs/assets/walkthrough/start-session.png" alt="The start form contains the CSV task and Telegram preset. Discord is checked above the Start session button.">
</picture>

### See what counted as progress

Open **What the monitor saw** on the newest history card. The first check
shows a failing case. By the second, the same input produces the expected
name and ID. The work panel runs both parsers on that input. The verdict beside
it illustrates the feedback Deep Work can speak on an ordinary productive
check. [Python CSV reader](https://docs.python.org/3/library/csv.html#csv.reader)

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/csv-progress-phone.png">
  <img src="docs/assets/walkthrough/csv-progress.png" alt="Splitting on commas breaks Rivera, Ana into pieces. The CSV reader keeps the name whole, the check passes, and the productive card explains the change.">
</picture>

### Notice a detour

Discord is still allowed when the conversation turns to weekend bowling.
Permission keeps the bug-report channel accessible. The content of the active
conversation determines whether it serves the task. An off-track verdict can
trigger a separate spoken nudge.

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/off-track-phone.png">
  <img src="docs/assets/walkthrough/off-track.png" alt="Two fictional Discord messages arrange Saturday bowling. The Off track card identifies the unrelated conversation.">
</picture>

### Correct a mistaken verdict

Next, you leave the editor to read the CSV rule about commas inside quoted
fields. The monitor sees the specification but marks the check off track.
Choose **Actually productive** on the latest card. Its effective label and the
session totals update. The original explanation stays visible, and **Restore
model verdict** reverses the correction. [CSV specification, section 2](https://www.rfc-editor.org/rfc/rfc4180.html#section-2) · [Verdict corrections](docs/verdict-corrections.md)

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/correct-verdict-phone.png">
  <img src="docs/assets/walkthrough/correct-verdict.png" alt="The same reading check before and after correction. The second card says Productive, Corrected by you, and Original model verdict: Off track, with the original explanation and a restore button.">
</picture>

### Open YouTube for one question

To look up a worked example, enter the goal, select **YouTube**, and request
ten minutes of temporary access. Monitoring continues and the grant uses no
social-break minutes.

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/request-access-phone.png">
  <img src="docs/assets/walkthrough/request-access.png" alt="The temporary access form requests a worked CSV example, a ten-minute duration, and YouTube.">
</picture>

One minute later the **Active** card shows nine minutes remaining. Choose
**Goal complete — stop access** as soon as you have the answer.

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/active-goal-phone.png">
  <img src="docs/assets/walkthrough/active-goal.png" alt="Active goal card showing the tutorial, YouTube, nine minutes remaining, and the button that ends access early.">
</picture>

### Take a social break and resume

While the grant is still open, choose **Social media allowance**, allow
**Reddit**, and start a five-minute break. The app reserves those minutes,
pauses monitoring, and suspends the YouTube grant while its timer runs.
**Stop break and resume work** after two minutes and three are refunded. The
still-active tutorial grant resumes and can then be closed.

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/take-break-phone.png">
  <img src="docs/assets/walkthrough/take-break.png" alt="Five-minute Reddit break request beside the active break. Monitoring is paused, 115 of 120 allowance minutes remain, and the tutorial grant is suspended above the resume button.">
</picture>

### Hand a check to a coding agent

Enable the **Agentic mode** watcher and choose **Apply setting**. While the
watcher reports the coding agent working, productivity monitoring pauses and
the website blocklist opens. When it reports idle, monitoring and the usual
website policy return. The same app processes remain targets in both views.
The counts describe the configured policy.

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/agent-watcher-phone.png">
  <img src="docs/assets/walkthrough/agent-watcher.png" alt="The busy watcher pauses monitoring and opens websites. Idle restores monitoring, Wikipedia and both feed blocks. App targets stay the same.">
</picture>

### End the session

Enter the exact phrase `I will not stop cool deepwork session` and choose
**Disable everything**. Monitoring stops. You can still read this session's
history until you start another session or exit the app. Use **Ctrl+C** in the
terminal to exit normally.

<picture>
  <source media="(max-width: 700px)" srcset="docs/assets/walkthrough/finish-session-phone.png">
  <img src="docs/assets/walkthrough/finish-session.png" alt="The filled confirmation field and Disable everything button beside the OFF dashboard, which retains four checks and the user's correction.">
</picture>

The dark dashboard views are cropped to the relevant controls. The parser
example and fictional Discord exchange are staged work screens displayed
beside them. [Reproduce the walkthrough images](docs/verification.md#regenerate-the-readme-walkthrough)

### Inputs and outputs at a glance

The walkthrough's verdicts are **scripted** to demonstrate the interface. They
are not model outputs and say nothing about model accuracy. The "expected"
column applies the [evaluation rules](docs/user-guide.md#productivity-evaluation-rules)
to each staged screen, so the table shows what a correct and an incorrect
verdict look like. Texts are quoted from
[`scripts/walkthrough/__main__.py`](scripts/walkthrough/__main__.py).

| Check | Input: what the screen showed | Output: verdict and explanation | Expected under the rules | Match |
|---|---|---|---|---|
| Productivity 1 | The test expects two fields from the record `"Rivera, Ana",42` | Productive: "Good start. The quoted-name check is open on the failing input." | Productive; capture one may praise engagement but not claim progress | ✅ |
| Productivity 2 | The first check returned three fields; after the switch to `csv.reader` it returns two | Productive: "Nice fix. The quoted name now stays in one field and the same check passes." | Productive; progress is supported by visible chronological change | ✅ |
| Productivity 3 | Discord is open to `#weekend-plans`; the messages discuss Saturday bowling | Off track: "The bowling conversation has drifted away from the importer bug." | Off track; an allowed group is permission, not evidence of work | ✅ |
| Productivity 4 | RFC 4180 is open at the rule about fields containing commas | Off track: "The editor is out of view and I don't see work on the importer." | Productive; a clearly topic-relevant reference counts | ❌ The user corrects it to productive |
| Watcher, busy | Scripted watcher result: coding agent working | Busy: website blocklist opens, monitoring pauses | Busy | ✅ |
| Watcher, idle | Scripted watcher result: agent idle | Idle: website policy and monitoring return | Idle | ✅ |

## Methodology and runtime flow

The operating loop is:

1. **Define intent:** enter one concrete work topic and explicitly allow only
   the website/app groups required for it.
2. **Enforce policy.** Apply the hosts list, publish the browser rules and
   repeatedly kill unallowed configured app processes.
3. **Observe:** after the scheduler's fixed wait, capture each monitor enumerated by mss
   plus one frame from camera index `0` when that read succeeds; resize, label,
   vertically stitch, and save the new composite as a JPEG.
4. **Evaluate evidence:** append that JPEG to the same-context rolling window,
   then send the available one-to-`PROGRESS_WINDOW_CAPTURES` images to OpenAI
   oldest first. Capture one judges current alignment; capture two onward can
   compare visible task-relevant change over time.
5. **Respond and audit:** if the monitoring context still matches, record the
   verdict in live state, then attempt its ordered session event and one spoken
   response. A persistence or feedback failure can leave the accepted verdict
   visible without a durable event or utterance. The latest verdict can be
   corrected without erasing the original model label.
6. **Change context deliberately:** task access, temporary goal access, breaks,
   session replacement, and agentic mode update enforcement and invalidate
   incompatible rolling comparison context.

The app does not train or fine-tune a model. Its methodology is runtime
observation plus prompted inference over a short rolling image history. The
main evidence is the visible task state; timestamps, cursor motion, video
frames, or posture changes alone are not treated as progress. You can play a
music video while you work, even on a full monitor. See the
[productivity evaluation rules](docs/user-guide.md#productivity-evaluation-rules)
for how the coach judges focused reading, physical work and other tasks.

### What happens when you run it

1. `main.py` parses `--smoke`, `--dry-hosts`, and `--open-browser`; `--help`
   exits before the runtime is imported.
2. A real-hosts dashboard run asks Windows for administrator approval (UAC)
   and relaunches itself elevated. Smoke and `--dry-hosts` skip this.
3. `.env` is loaded into an immutable configuration, and logging starts in the
   terminal and in `logs/deepwork_YYYYMMDD_HHMMSS.log`. A missing API key stops
   startup.
4. The real hosts-file blocker or the dry-run blocker is selected.
5. State, storage, one shared OpenAI client, the analyzers, the message and
   speech workers, the scheduler, and the Flask app are built. Only allowance
   usage and topic history are restored from `results/state.json`;
   `projects.json` is read once.
6. Shutdown cleanup is registered with `atexit`.
7. `--smoke` runs one capture, analysis, and speech attempt, then exits.
   Otherwise the three fixed-delay loops start, the dashboard binds
   `127.0.0.1:UI_PORT`, and with `--open-browser` one tab opens after `/status`
   answers.
8. The app waits in OFF. **Start session** applies the hosts policy (only
   logged with `--dry-hosts`); the enforcer repeats every `KILL_INTERVAL_S`, the monitor captures
   `CAPTURE_INTERVAL_S` after each finished check, and an enabled agent watcher
   polls every `AGENT_CHECK_INTERVAL_S`.
9. **Disable** returns to OFF and requests hosts cleanup. **Ctrl+C** runs the
   registered shutdown: OFF, final events, hosts cleanup, state save, and
   bounded worker cleanup.

The canonical sequence is
[Wrapper phases and process lifecycle](docs/architecture.md#wrapper-phases-and-process-lifecycle).

## Install and set up

### Requirements

- Windows 11. Hosts editing, UAC relaunch, DirectShow camera capture, process
  policy, and audio playback are Windows-specific.
- [Git for Windows](https://git-scm.com/install/windows).
- [uv](https://docs.astral.sh/uv/getting-started/installation/) on `PATH`.
  The checked-in `.python-version` selects Python 3.13; uv can install that
  interpreter and creates the repository-local `.venv`.
- Internet access and an
  [OpenAI API key](https://platform.openai.com/api-keys) with access and API
  billing for the configured models. ChatGPT subscriptions and API billing are
  [managed separately](https://help.openai.com/en/articles/9039756).
- Administrator approval only for real hosts-file enforcement.
- For feed blocking, load the [extension folder](extension) once per profile
  and open the dashboard there. Follow the [Chrome and Edge setup steps](docs/user-guide.md#feed-blocking-in-chrome-and-edge).
- A webcam is optional: an unsuccessful read omits its panel. Audio is optional
  for enforcement, although speech failures are logged.

If Git or uv is missing, install them in PowerShell via
[winget](https://learn.microsoft.com/en-us/windows/package-manager/winget/) and
open a new terminal:

```powershell
winget install --id Git.Git -e --source winget
winget install --id astral-sh.uv -e --source winget
git --version
uv --version
```

### Reproduce the environment

Run these commands from the directory in which you want the checkout:

```powershell
git clone https://github.com/BurnyCoder/deep-work-jarvis-waifu-supervisor.git deep-work
Set-Location deep-work
uv sync --locked
Copy-Item .env.example .env
notepad .env
```

Replace `sk-your-key-here` in `.env` with the API key, and never commit or
paste the key into logs. python-dotenv accepts quoted and unquoted values; see
its [file-format documentation](https://saurabh-kumar.com/python-dotenv/#file-format).
For offline speech playback, also change `TTS_ENGINE=pyttsx3`; vision and text
generation still use OpenAI.

`uv sync --locked` verifies the checked-in lockfile and installs its exact
resolution into `./.venv`. Run from the repository root because
`projects.json`, `logs/`, and `results/` are current-directory-relative.
Existing process environment variables override matching `.env` values.

Check the local setup without using admin rights, capture hardware, or OpenAI:

```powershell
uv lock --check
uv run python main.py --help
uv run pytest
```

## Run and use the app

Choose a command with its side effects in mind:

| Command | What it runs | Important side effects |
|---|---|---|
| `uv run python main.py --dry-hosts --open-browser` | Dashboard and all scheduler loops; opens one browser tab after readiness | No UAC or hosts writes. **After Start it can block pages through the extension, kill apps, capture/upload images, call APIs, write artifacts and speak.** |
| `uv run python main.py --dry-hosts` | Same dry-hosts application; open the logged URL yourself | Same non-host side effects as above |
| `uv run python main.py --smoke` | One direct `smoke test` capture → productivity analysis → possible speech attempt | Uses real capture/OpenAI/audio and writes artifacts; no HTTP server, scheduler threads, hosts writes, app killing, agent watch, start event, or good-luck message |
| `uv run python main.py` | Full dashboard and enforcement | Requests UAC; after Start, writes the hosts file, kills configured apps, captures/uploads, calls APIs, stores, and speaks |
| `Start Deep Work.bat` | Self-elevating launcher for the full command with `--open-browser` | Same effects as the full run; enforcement and monitoring side effects begin after Start |

`--open-browser` is opt-in for terminal runs. Otherwise, open the
`control panel listening:` URL printed in the terminal. The dashboard is
served by Werkzeug only on `127.0.0.1`; it has no authentication or CSRF
protection and must not be exposed as a production or network service.

Use the [illustrated session](#a-session-from-start-to-finish) for the controls.
Starting a session leaves the scheduler's existing countdowns in place. One
temporary goal grant can run at a time, for 1–240 minutes or until session end.
Task access stays active during both away and social breaks. A genuine change
to the latest verdict adds a correction event and queues an acknowledgement.

The [access catalog](docs/user-guide.md#access-groups) contains 17 groups.

- **Web only:** Reddit, YouTube, X / Twitter, Hacker News, LinkedIn, Bluesky,
  Substack, Facebook, LessWrong, EA Forum, 4chan and Wikipedia.
- **Web via extension** includes the Hugging Face feed and GitHub feed.
  The extension also covers Wikipedia subdomains beyond the hosts list.
- **Web + app:** Discord opens its configured domains and spares
  `discord.exe`.
- **App only:** Telegram and Steam spare their configured exact process names.

Hosts policy enumerates explicit domains; it is not wildcard filtering. App
policy kills case-insensitive exact process-name matches abruptly, without
checking executable path or owner. See [Using Deep Work](docs/user-guide.md)
for ON/OFF/BREAK behavior, allowance accounting, goal access, agentic mode,
verdict corrections, and known input limitations.

### Dashboard

The dashboard waits three seconds after each status request finishes before
polling again while visible; slow requests extend that interval. It keeps the
last good view through temporary failures. Domain counts describe desired
hosts policy, including in dry-hosts mode. Requested browser blocks appear
separately. Neither display verifies actual network access.

## Configuration

The committed `.env.example` is the copyable source of defaults:

| Variable | Default | Purpose |
|---|---:|---|
| `OPENAI_API_KEY` | none | Required API credential |
| `VISION_MODEL` | `gpt-6-luna` | Productivity vision model; must support `detail="original"` |
| `PROGRESS_REASONING_EFFORT` | `medium` | Productivity response reasoning effort |
| `AGENT_VISION_MODEL` | `gpt-6-luna` | Agent-activity vision model |
| `AGENT_REASONING_EFFORT` | `medium` | Agent-activity reasoning effort |
| `TEXT_MODEL` | `gpt-6-luna` | Feedback-message model |
| `TEXT_REASONING_EFFORT` | `medium` | Feedback-message reasoning effort |
| `TTS_ENGINE` | `openai` | Exact `openai` selects OpenAI speech; every other value currently falls back to pyttsx3 |
| `TTS_MODEL` | `gpt-4o-mini-tts` | OpenAI speech model; OpenAI lists it for [removal on January 6, 2027](https://developers.openai.com/api/docs/deprecations), and its documented replacement (`gpt-realtime-2.1-mini`) requires the Realtime API rather than `/v1/audio/speech` ([text-to-speech guide](https://developers.openai.com/api/docs/guides/text-to-speech)) |
| `TTS_VOICE` | `coral` | One of OpenAI's 13 built-in speech voices ([voice options](https://developers.openai.com/api/docs/guides/text-to-speech#voice-options)) |
| `CAPTURE_INTERVAL_S` | `300` | Seconds waited after a completed productivity tick before the next tick begins |
| `PROGRESS_WINDOW_CAPTURES` | `5` | Maximum retained same-context captures; minimum 2, comparison starts at capture 2 |
| `KILL_INTERVAL_S` | `3` | Fixed delay between enforcement ticks |
| `AGENT_CHECK_INTERVAL_S` | `60` | Fixed delay after each agent-watch tick, including an ineligible skipped tick |
| `DAILY_SOCIAL_CAP_MIN` | `120` | Local-date social-break reservation cap |
| `UI_PORT` | `5000` | Loopback dashboard port |

A test (`tests/test_readme_contract.py`) fails if this table drifts from
`.env.example`.

`BATCH_SIZE` is accepted only as a compatibility fallback when
`PROGRESS_WINDOW_CAPTURES` is absent. Numeric validation is sparse: use
integers, keep scheduler delays positive, keep the progress window at least 2,
use a nonnegative allowance, and choose a valid TCP port. Nonpositive delays
can cause tight loops and excessive API/CPU usage.

The three text/image workloads default to
[GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna), which
supports image input, structured outputs, and the configured reasoning levels.
Existing `.env` model overrides take precedence over these defaults; update
all three model variables when upgrading an existing installation, then restart
the app. Keep any independently chosen reasoning settings.

Productivity requests use `detail="original"` for dense screen content, subject
to the selected model's support and sizing limits. Each source tile is already
resized to 960 pixels wide and the composite is JPEG-compressed, so it is not
native monitor resolution. Agent-watch requests use low detail. Verify model
replacements with the current
[vision input guide](https://developers.openai.com/api/docs/guides/images-vision#choose-an-image-detail-level)
and the [model-migration checks](docs/verification.md#model-migration-checks).

### Optional project presets

Create `projects.json` in the repository root to add reusable access groups:

```json
{
  "Documentation": ["youtube", "substack"],
  "Community support": ["discord", "telegram"]
}
```

The file is loaded once at startup. Names must be nonempty and values must be
arrays containing only canonical group keys. A selected preset is unioned with
the checked one-off groups. `projects.json` is **not gitignored**, so do not
put confidential project names in it unless you intend to track them.

## What the project stores

| Path | Contents |
|---|---|
| `logs/deepwork_YYYYMMDD_HHMMSS.log` | Timestamped runtime log; complete textual LLM prompts and semantic outputs also appear uncut in the terminal |
| `results/captures/*.jpg` | Timestamped quality-80 stitched monitor/webcam composites |
| `results/llm/*.json` | Returned text, productivity-vision, and agent-watch responses, including refusals; vision records reference local capture paths instead of duplicating base64 |
| `results/sessions/YYYYMMDD.jsonl` | Append-only session, policy, break, agent, verdict, and correction events |
| `results/state.json` | Persisted allowance usage and topic history |

Live sessions, grants, verdict timelines, and scheduler state do not reload
after restart. Files are unencrypted, have no automatic rotation or pruning,
and can contain private data. `.env`, `logs/`, and `results/` are
gitignored; never force-add them.

## Data, privacy, and cost

- The [extension](docs/privacy-and-data.md#browser-extension) checks page
  addresses locally. It requests only the blocked group keys from Deep Work.
  Screenshots taken by the separate productivity monitor can still include tabs.
- A productivity request uploads the current rolling set of one through
  `PROGRESS_WINDOW_CAPTURES` stitched JPEGs. Each can include every monitor and
  camera index `0`, plus the complete topic, permanent access groups, and any
  active goal-access goal/groups. Agent watching uploads one low-detail stitched
  JPEG per eligible check. Text-feedback requests upload a bounded current
  session summary, including at most five recent monitor observations.
- `TTS_ENGINE=openai` uploads each utterance that reaches its speaker to the Speech API,
  streams a temporary WAV, plays it, and deletes it after successful playback;
  an exception can leave that temp file. pyttsx3 keeps synthesis/playback local.
- The code does not pass `store=False` to Responses calls. OpenAI says API data
  is not used to train its models unless an organization opts in, but default
  Responses application state is retained for at least 30 days and default
  abuse-monitoring logs may be retained for up to 30 days. Review the current
  [OpenAI API data controls](https://developers.openai.com/api/docs/guides/your-data#storage-requirements-and-retention-controls-per-endpoint)
  for account controls, endpoint details, and exceptions.
- The application does not calculate cost. Rolling productivity requests resend
  retained images, agentic mode adds vision calls, some transitions/corrections
  add text calls, and OpenAI TTS adds speech calls. Check current model
  [pricing](https://developers.openai.com/api/docs/pricing) and your API usage.

See [Privacy, data, retention, and cost](docs/privacy-and-data.md) before using
real personal or employer data.

## Shutdown and recovery

![Separate OFF-mode example showing retained Discord task access and a zero social allowance](docs/assets/dashboard-policy.png)

In this separate verification fixture the allowance is configured to zero.
Discord remains listed as last-session task access, while the enforcement
cards both read **Off**. [Open the original screenshot at full size](docs/assets/dashboard-policy.png).

Normal Disable from an active mode and registered shutdown after an active run
attempt serialized hosts cleanup. Cleanup is still best-effort: a hard kill,
power loss, or process crash can skip `atexit`; startup, Disable while already
OFF, and shutdown from an untouched OFF start do not proactively remove a stale
fence. Run only one instance because hosts and local state files have no
cross-process lock.

If a previous run left websites blocked:

1. Exit every Deep Work instance.
2. Open `C:\Windows\System32\drivers\etc\hosts` as Administrator.
3. Remove the section from `# >>> deepwork block start` through
   `# <<< deepwork block end`, inclusive. Preserve every other line.
4. Run `ipconfig /flushdns` in an elevated terminal.

Back up the file before editing. An unmatched start marker is especially
dangerous because a later apply/clear treats everything after it as owned
content. See [Troubleshooting](docs/troubleshooting.md) for startup, port,
hosts, resolver, capture, audio, OpenAI, and artifact failures.

## Verification

The repository's hardware/network/admin-free automated suite uses temporary
files, generated images, fake clients, Flask requests, and thread coordination:

```powershell
uv lock --check
uv run pytest
uv run python main.py --help
```

That suite is not proof that Windows hosts edits, UAC, the local devices, the
network, model access, or nondeterministic model judgments work on a particular
machine. `--smoke` is the shortest real capture/API/audio path, while the
interactive `--dry-hosts` run exercises the UI and loops without hosts writes.
Use the bounded, side-effect-labeled checks in
[Verification](docs/verification.md).

Run `node --test tests/dashboard.test.cjs tests/browser-extension.test.cjs`
for dashboard and extension regressions with the built-in Node.js
[test runner](https://nodejs.org/api/test.html).
The [Chromium verification](docs/verification.md#browser-extension) runs in a disposable profile.
[Node.js](https://nodejs.org/en/download)
22 or later is a test-only prerequisite (Node.js 20 reached EOL in April 2026;
see [Node.js previous releases](https://nodejs.org/en/about/previous-releases));
the application and Python tests do not require it. See the
[independent fact-check record](reports/2026-12-06-independent-fact-check.md)
(and earlier records in the [experiment index](reports/README.md)) for evidence,
corrections, sources, and remaining verification limits.

With Microsoft Edge installed, one command rebuilds every README figure: the
walkthrough screenshots, the X card and poster, and the animated tour. It uses
a staged session, temporary storage, a dry hosts backend, and no OpenAI calls
([details](docs/verification.md#regenerate-the-readme-walkthrough)):

```powershell
uv run --locked --with playwright==1.65.3 python -m scripts.walkthrough
```

## Roadmap

These are open items drawn from documented limitations, not commitments.

- [ ] **Measure verdict accuracy.** Build a consented, labeled set of capture
  windows; report off-track precision and recall with confidence intervals
  against simple baselines such as "always productive" and a window-title rule.
- [ ] **Migrate speech** before OpenAI removes `gpt-4o-mini-tts`. Its
  documented replacement needs the Realtime API rather than `/v1/audio/speech`
  ([deprecations](https://developers.openai.com/api/docs/deprecations)).
- [ ] **Add a post-inference context check to the agent watcher.** A concurrent
  mode or session change can currently publish a stale result
  ([architecture](docs/architecture.md#full-runtime-flow)).
- [ ] **Make hosts writes safer:** atomic replace, a backup, a cross-process
  single-instance lock, and stale-fence detection at startup
  ([troubleshooting](docs/troubleshooting.md#a-stale-hosts-block-remains-after-exit)).
- [ ] **Validate configuration at the boundary**, including positive scheduler
  delays and a strict `TTS_ENGINE` value ([configuration](#configuration)).
- [ ] **Offer retention controls:** optional `store=False` for Responses calls,
  plus local artifact pruning or encryption
  ([privacy guide](docs/privacy-and-data.md)).
- [ ] **Protect the loopback dashboard** with a CSRF token or local
  authentication ([run notes](#run-and-use-the-app)).
- [ ] **Add CI** that runs `uv lock --check`, `uv run pytest`, and the Node
  dashboard tests. No `.github/workflows` are tracked yet.
- [ ] **Declare `pydantic` as a direct dependency.** `deepwork/monitoring/analyzer.py`
  imports it, but `pyproject.toml` currently gets it only through `openai`.
- [ ] **Cover unlisted alternate domains** such as Substack author subdomains,
  which explicit hosts entries miss ([troubleshooting](docs/troubleshooting.md#a-selected-blocked-site-still-opens)).

## Glossary

<details>
<summary>Terms used in this README, in plain words and technical terms</summary>

| Term | In plain words | Technical meaning |
|---|---|---|
| Hosts file | A Windows list that says which address a website name points to | `C:\Windows\System32\drivers\etc\hosts`; Deep Work writes blocked names to `127.0.0.1` and `::1` inside one marker-fenced section |
| DNS flush | Making Windows forget cached website addresses | `ipconfig /flushdns` clears the resolver cache so new hosts entries apply |
| DoH | A way some apps look up addresses that skips Windows' list | DNS over HTTPS; software with its own resolver may bypass the hosts file |
| UAC | The Windows "allow this app to make changes?" prompt | User Account Control; the app relaunches itself with the `runas` verb to edit the hosts file |
| Loopback | An address only your own computer can reach | `127.0.0.1`; the dashboard binds there and has no authentication |
| CSRF | A trick where another web page sends requests to a local app | Cross-site request forgery; the dashboard has no CSRF defense, so keep it local |
| Fixed-delay loop | "Wait, do the job, wait again" | Each scheduler interval starts after the previous tick finishes, not on a wall clock |
| Rolling window | The last few screenshots, compared together | A bounded deque of at most `PROGRESS_WINDOW_CAPTURES` same-context captures sent oldest first |
| Monitoring context | "What you are allowed to do right now" | An immutable, revisioned snapshot of topic, task groups, and goal grant; any change resets the window |
| Responses API | OpenAI's service for sending text and images to a model | `client.responses.parse` / `create` in the OpenAI Python SDK |
| Structured output | The model must answer in a fixed form | A Pydantic schema (`productive`, `reason`, `observed`) the response must parse into |
| Image detail | How closely the model looks at a picture | The Responses `detail` setting: `original` for productivity, `low` for the agent watcher |
| Reasoning effort | How long the model thinks before answering | A per-request setting (`medium` by default) for reasoning models |
| Model label vs. effective label | What the AI said vs. what currently counts | `model_productive` is immutable; `productive` reflects your latest correction |
| JSONL | A log file with one record per line | Append-only `results/sessions/YYYYMMDD.jsonl` events, retried on transient write failures |
| FIFO | First in, first out | One speech worker plays queued utterances in order |
| TTS / SAPI5 | The computer reading text aloud | OpenAI Speech API, or offline Windows Speech API voices through pyttsx3 |
| `atexit` | Cleanup when the program closes normally | Python's shutdown hook; a hard kill or crash skips it |
| Dry hosts | Skips edits to the Windows hosts file | `--dry-hosts` logs hosts changes. Extension blocking, app killing, capture and API calls remain active after Start |
| Smoke test | One quick real run of the main path | `--smoke` performs one capture, analysis, and speech attempt and exits |

</details>

## More documentation

The canonical [documentation index](docs/README.md) routes detailed operating,
architecture, privacy, startup, recovery, verification, verdict-correction, and
maintainer information to one owning page. Follow those links when the concise
overview here is not enough.

The code is the behavioral source of truth. Documentation claims in this
repository are intended to describe the checked-in implementation, not a
planned feature.

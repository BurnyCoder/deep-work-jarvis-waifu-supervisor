# Deep Work: Windows Productivity Enforcement

Deep Work is a personal Windows 11 focus app. During a session it can block
configured websites through the Windows hosts file, abruptly terminate named
distraction apps, capture the monitors enumerated by mss plus camera index `0` when readable,
ask OpenAI vision models whether the visible work matches the stated task, and
speak feedback. A loopback-only Flask dashboard controls the session and shows
the current policy, timers, scheduler health, and accepted verdict history.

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
  <img src="docs/assets/walkthrough/agent-watcher.png" alt="Busy and idle watcher views show the web policy opening and returning, monitoring pausing and resuming, and the same app target count.">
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

## Methodology and runtime flow

The operating loop is:

1. **Define intent:** enter one concrete work topic and explicitly allow only
   the website/app groups required for it.
2. **Enforce policy:** reconcile the desired website policy into one fenced
   hosts-file section and repeatedly kill unallowed configured app processes.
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
frames, or posture changes alone are not treated as progress. The full
evaluation contract and its static-work cases are in
[the user guide](docs/user-guide.md).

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
| `uv run python main.py --dry-hosts --open-browser` | Dashboard and all scheduler loops; opens one browser tab after readiness | No UAC or hosts writes, **but after Start it can kill apps, capture/upload images, call APIs, write artifacts, and speak** |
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

The canonical access catalog contains 14 groups:

- **Web only:** Reddit, YouTube, X / Twitter, Hacker News, LinkedIn, Bluesky,
  Substack, Facebook, LessWrong, EA Forum, and 4chan.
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
policy, including in dry-hosts mode, rather than measured network blocking.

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

Dashboard JavaScript regressions also use Node.js's built-in
[test runner](https://nodejs.org/api/test.html):
`node --test tests/dashboard.test.cjs`. [Node.js](https://nodejs.org/en/download)
22 or later is a test-only prerequisite (Node.js 20 reached EOL in April 2026;
see [Node.js previous releases](https://nodejs.org/en/about/previous-releases));
the application and Python tests do not require it. See the
[independent fact-check record](reports/2026-12-06-independent-fact-check.md)
(and earlier records in the [experiment index](reports/README.md)) for evidence,
corrections, sources, and remaining verification limits.

## More documentation

The canonical [documentation index](docs/README.md) routes detailed operating,
architecture, privacy, startup, recovery, verification, verdict-correction, and
maintainer information to one owning page. Follow those links when the concise
overview here is not enough.

The code is the behavioral source of truth. Documentation claims in this
repository are intended to describe the checked-in implementation, not a
planned feature.

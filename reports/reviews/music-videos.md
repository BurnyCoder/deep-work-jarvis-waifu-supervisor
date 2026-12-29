# Music videos during work

The [productivity rule](../../docs/user-guide.md#productivity-evaluation-rules)
should give the same credit to work with a music video playing as it would
with the player hidden. The old prompt required a small player and visible
progress after the first capture, even for legitimate static work. The
[analyzer](../../deepwork/monitoring/analyzer.py) now applies normal task and
goal criteria to the other evidence. The [nudge](../../deepwork/feedback/messages.py)
can name a video only when the verdict identifies watching it instead of working.
The [access policy](../../deepwork/access_policy.py) is unchanged.

## Verification

The [analyzer tests](../../tests/test_analyzer.py) inspect the instructions sent
on first and subsequent requests. The [feedback tests](../../tests/test_feedback.py)
check the separate nudge prompt. Following OpenAI's
[evaluation guidance](https://developers.openai.com/api/docs/guides/evaluation-best-practices),
I also checked live GPT-6 Luna verdicts with synthetic screen panels.

| Scene | Observed verdict and feedback |
|---|---|
| An unchanged terminal showed a smoke test running while a full-screen music video advanced on another monitor. | Productive on both checks. The comparison credited the running job without claiming that the test had advanced. |
| A writer added examples of missing and zero values to a CSV guide under a matching temporary goal. The video occupied the other monitor. | Productive on both checks. The comparison cited the new examples. |
| Only the player was visible, with YouTube allowed for the writing session. | Off track. The nudge directed the writer back to the guide. |
| Follow-up with the same initial draft, goal and playback sequence, but no edits or other engagement. | Productive initially, then off track. The nudge asked for the missing comparison and left the video out. |

The two writing sequences began with identical JPEGs. Only the editor differed
between their second images. I checked the image order in the saved requests,
the session events and the text queued for speech. These examples cannot
establish a general error rate or show how accurately the model infers attention.

An active session ruled out starting a concurrent hardware smoke run. I used
the [smoke function](../../main.py) and [monitor ticks](../../deepwork/scheduler.py)
with isolated storage, injected panels and a recording speech queue. This
left camera capture, actual playback and enforcement untested. The initial
test client failed certificate verification. The isolated retry used an
[HTTPX SSL context](https://www.python-httpx.org/advanced/ssl/#configuring-client-instances)
with Windows trust and verification enabled. No runtime configuration changed.

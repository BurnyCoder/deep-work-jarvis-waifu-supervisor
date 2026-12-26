# Feed and Wikipedia blocking review

The acceptance criterion was that each target could be blocked and released
independently, without losing repository or model access. The
[route choices and sources](../../docs/user-guide.md#feed-blocking-in-chrome-and-edge)
define the scope. A block on either entire work domain would fail that criterion.

## Checks and findings

- [Flask tests](../../tests/test_webui.py) exercised Start, a project preset,
  a goal suspended during a break, agent activity and Disable. The policy
  response contained only group keys. Feed-only changes left hosts alone.
- The [hosts writer](../../deepwork/blocking/hosts_blocker.py) applied the
  configured IPv4 and IPv6 mappings to a temporary file. Granting Wikipedia
  removed its entries and browser rule while preserving both feed blocks.
  Clearing restored the fixture. The system DNS cache and hosts file were
  untouched.
- [Filter tests](../../tests/browser-extension.test.cjs) covered lookalike
  domains and ordinary work URLs. The [Chromium check](../../scripts/verify_extension.py)
  confirmed blocked navigations, an open page changing paths, release on a
  permission change and cleanup after server loss. The real Chrome profile
  check covered installation and connection with enforcement off.
- The dashboard initially lost its warning about actual website access. The
  [dashboard regression suite](../../tests/test_webui.py) caught
  this and the warning is present again.
- Some loopback responses stopped before the end of the expanded dashboard.
  The same symptom occurred with a plain Python client on threaded Werkzeug.
  Removing duplicate HTML comments reduced page size but left incomplete
  transfers. The [dashboard route](../../deepwork/webui/app.py) now negotiates
  [gzip](https://docs.python.org/3/library/gzip.html#gzip.compress) for the form
  page. Repeated compressed loads decoded to the full Flask response and
  the Edge walkthrough completed. These checks do not identify the cause of
  the connection resets or guarantee delivery for clients using plain HTML.

## Limits

The browser check used synthetic content and isolated networking. It cannot
establish what a signed-in site renders or whether it will move its feed.
The [worker](../../extension/worker.js) applies a local list of rules and
releases them if the app stops answering. Browser enforcement can therefore
lag a permission change or drop during an outage. The connection indicator
does not attest to any specific tab or to the Windows resolver. See the
[verification procedure](../../docs/verification.md#browser-extension) and
[extension data boundaries](../../docs/privacy-and-data.md#browser-extension).

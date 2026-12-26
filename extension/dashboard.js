// Only a Deep Work dashboard at the loopback root should initiate pairing.
// The worker validates the browser-supplied origin and the policy endpoint.
const statusLine = document.getElementById("feed-extension");
if (location.pathname === "/" && statusLine) {
  function showConnection(connected) {
    statusLine.dataset.connected = String(connected);
    statusLine.textContent = connected
      ? "Feed blocker connected in this browser profile"
      : "Feed blocker disconnected. Reload the dashboard to reconnect.";
  }

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "session" && changes.connected) showConnection(changes.connected.newValue);
  });
  chrome.runtime.sendMessage("dashboard").then(showConnection, () => showConnection(false));
}

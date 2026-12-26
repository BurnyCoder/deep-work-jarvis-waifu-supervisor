// Network rules cannot cover an open page or a history.pushState navigation.
// Keep work intact behind an opaque modal until access or the URL changes.
// https://developer.mozilla.org/en-US/docs/Web/API/HTMLDialogElement/showModal
const pause = document.createElement("dialog");
pause.id = "deep-work-paused";
pause.setAttribute("aria-label", "Page paused by Deep Work");
pause.textContent = "Deep Work has paused this page. You can grant access from the dashboard for a task or break.";
pause.addEventListener("cancel", (event) => event.preventDefault());

let blocked = [];
function applyGuard() {
  const restricted = BROWSER_RULES.some(({ key, filter }) =>
    blocked.includes(key) && new RegExp(filter, "i").test(location.href));
  if (restricted && !pause.open) {
    document.documentElement.append(pause);
    pause.showModal();
  } else if (!restricted && pause.open) {
    pause.close();
    pause.remove();
  }
}

// The worker enables session access on pairing. Tabs opened before pairing
// also listen for the first storage update. Re-read after history restoration.
async function restorePolicy() {
  const data = await chrome.storage.session?.get("blocked");
  blocked = data?.blocked || [];
  applyGuard();
}

chrome.storage.onChanged.addListener((changes, area) => {
  if (area === "session" && changes.blocked) {
    blocked = changes.blocked.newValue || [];
    applyGuard();
  }
});
// https://developer.mozilla.org/en-US/docs/Web/API/Navigation/currententrychange_event
window.navigation?.addEventListener("currententrychange", applyGuard);
window.addEventListener("pageshow", restorePolicy);
restorePolicy();

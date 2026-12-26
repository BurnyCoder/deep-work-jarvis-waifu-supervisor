// The dashboard chooses groups. Only this packaged extension defines URLs.
// Never relay page addresses or the full session snapshot to either side.
importScripts("rules.js");

const loopback = /^http:\/\/127\.0\.0\.1(:[0-9]+)?$/;
let lastPolicy;
let timer;
let pending = Promise.resolve();

async function readPolicy(origin) {
  // Restrict both the initial request and any redirect to avoid fetching an
  // arbitrary destination on behalf of a page.
  // https://developer.chrome.com/docs/extensions/develop/concepts/network-requests
  if (!loopback.test(origin)) return null;
  try {
    const response = await fetch(origin + "/browser-policy", {
      cache: "no-store", credentials: "omit", redirect: "error", signal: AbortSignal.timeout(2000),
    });
    if (!response.ok) return null;
    const { blocked_browser_groups: keys } = await response.json();
    return Array.isArray(keys) ? BROWSER_RULES.filter((rule) => keys.includes(rule.key)) : null;
  } catch {
    // A stopped server must release the browser even after a hard app exit.
    return null;
  }
}

async function syncPolicy(dashboard) {
  const { origin } = await chrome.storage.local.get("origin");
  if (!origin && !dashboard) return false;
  const rules = await readPolicy(dashboard || origin);
  if (dashboard && dashboard !== origin) {
    // A different loopback app cannot displace the saved port with a 404.
    if (!rules) return false;
    await chrome.storage.local.set({ origin: dashboard });
  }

  clearTimeout(timer);
  if (rules) timer = setTimeout(() => refresh(), 3000);
  const blocked = (rules || []).map((rule) => rule.key);
  const policy = { connected: Boolean(rules), blocked };
  const signature = JSON.stringify(policy);
  if (lastPolicy !== signature) {
    // Replace this extension's own in-memory rules atomically, including after
    // a worker restart. Never intercept API calls, subresources or downloads
    // initiated by client libraries.
    // https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest#method-updateSessionRules
    await chrome.declarativeNetRequest.updateSessionRules({
      removeRuleIds: BROWSER_RULES.map((rule) => rule.id),
      addRules: (rules || []).map(({ id, filter }) => ({
        id, action: { type: "block" },
        condition: { regexFilter: filter, resourceTypes: ["main_frame"] },
      })),
    });
    // Share just these decisions with our isolated content scripts, in memory.
    // https://developer.chrome.com/docs/extensions/reference/api/storage#storage_areas
    await chrome.storage.session.setAccessLevel({ accessLevel: "TRUSTED_AND_UNTRUSTED_CONTEXTS" });
    await chrome.storage.session.set(policy);
    lastPolicy = signature;
  }
  return policy.connected;
}

function refresh(dashboard) {
  // Serialize navigation, timer and wake-up events. Never let a slow earlier
  // fetch reinstall a stale set of blocks after a newer transition.
  pending = pending.then(() => syncPolicy(dashboard)).catch((error) => {
    console.error("Could not update Deep Work rules", error);
    return false;
  });
  return pending;
}

chrome.runtime.onMessage.addListener((message, sender, respond) => {
  // Learn the actual UI_PORT from the browser, never a page-supplied URL.
  if (message !== "dashboard" || sender.frameId !== 0 || !loopback.test(sender.origin)) return;
  refresh(sender.origin).then(respond);
  return true; // https://developer.chrome.com/docs/extensions/develop/concepts/messaging
});

// Timers alone cannot wake a suspended Manifest V3 worker. Recheck the
// remembered dashboard after browser restart or when it comes back online.
// https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle
chrome.alarms.onAlarm.addListener(() => refresh());
chrome.runtime.onStartup.addListener(() => refresh());
chrome.alarms.create("deep-work", { periodInMinutes: 0.5 });

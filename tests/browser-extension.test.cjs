// Exercise the exact filters consumed by Chromium and by same-document navigation.
// Node VM keeps these regressions independent of a browser, user profile or network.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");
const read = (name) => fs.readFileSync(path.join(__dirname, "../extension", name), "utf8");

test("feed rules match top-level destinations, never repository and research paths", () => {
  const rules = vm.runInNewContext(read("rules.js") + "\nBROWSER_RULES");
  const matches = (url) => rules.filter((r) => new RegExp(r.filter, "i").test(url)).map((r) => r.key).join();
  for (const url of [
    "https://github.com/feed", "https://www.github.com/feed/?after=abc",
    "https://github.com/dashboard-feed#today", "https://github.com/dashboard/feed",
  ]) assert.equal(matches(url), "github_feed", url);
  for (const url of [
    "https://huggingface.co/", "https://huggingface.co/?feed=following",
    "https://huggingface.co/feed/", "https://www.huggingface.co/posts?sort=trending",
  ]) assert.equal(matches(url), "huggingface_feed", url);
  for (const url of [
    "https://wikipedia.org/", "http://cs.m.wikipedia.org/wiki/Praha",
    "https://zh-min-nan.wikipedia.org/wiki/Foo", "https://new-edition.wikipedia.org/",
  ]) assert.equal(matches(url), "wikipedia", url);
  for (const url of [
    "https://github.com/", "https://github.com/dashboard", "https://github.com/issues",
    "https://github.com/feed-reader/project", "https://github.com/org/feed",
    "https://github.com/org/project/pull/42", "https://github.com/org/project.git",
    "https://github.com/login?return_to=/feed", "https://api.github.com/feed",
    "https://huggingface.co/models", "https://huggingface.co/user/model",
    "https://huggingface.co/datasets/org/data", "https://huggingface.co/spaces/org/app",
    "https://huggingface.co/posts/user/123", "https://huggingface.co/papers",
    "https://huggingface.co/api/models", "https://huggingface.co/docs",
    "https://en.wikipedia.org.example.org/", "https://notwikipedia.org/",
    "https://commons.wikimedia.org/", "https://github.com.example.com/feed",
  ]) assert.equal(matches(url), "", url);
});

test("worker pairs only with loopback, uses local rules and clears them after disconnect", async () => {
  const events = {};
  const listen = (name) => ({ addListener(handler) { events[name] = handler; } });
  let origin, response, session;
  const calls = [], writes = [];
  const context = vm.createContext({
    URL, AbortSignal, console, setTimeout() {}, clearTimeout() {},
    importScripts: (name) => vm.runInContext(read(name), context),
    chrome: {
      storage: {
        local: { get: async () => ({ origin }), set: async (data) => { origin = data.origin; } },
        session: { setAccessLevel() {}, set: async (data) => { session = data; } },
      },
      alarms: { create() {}, onAlarm: listen("alarm") },
      runtime: { onMessage: listen("message"), onStartup: listen("startup"), onInstalled: listen("install") },
      declarativeNetRequest: { updateSessionRules: async (data) => writes.push(data) },
    },
    fetch: async (url, opts) => {
      calls.push({ url, opts });
      if (!response) throw new Error("offline");
      return { ok: true, json: async () => response };
    },
  });
  vm.runInContext(read("worker.js"), context);
  const connect = (origin) => new Promise((resolve) => {
    if (!events.message("dashboard", { origin, frameId: 0 }, resolve)) resolve(false);
  });
  await connect("https://github.com");
  await connect("http://127.0.0.1.example.org");
  assert.equal(calls.length, 0);

  response = { blocked_browser_groups: ["github_feed", "github_feed", "arbitrary"] };
  await connect("http://127.0.0.1:31001");
  assert.equal(origin, "http://127.0.0.1:31001");
  assert.equal(calls.at(-1).url, origin + "/browser-policy");
  assert.equal(calls.at(-1).opts.credentials, "omit");
  assert.equal(calls.at(-1).opts.redirect, "error");
  const change = writes.at(-1);
  assert.equal(change.addRules.length, 1);
  assert.equal(change.addRules[0].action.type, "block");
  assert.deepEqual([...change.addRules[0].condition.resourceTypes], ["main_frame"]);
  assert.deepEqual([...session.blocked], ["github_feed"]);

  response = { blocked_browser_groups: [] };
  await events.alarm();
  assert.equal(writes.at(-1).addRules.length, 0);
  assert.ok(writes.at(-1).removeRuleIds.includes(change.addRules[0].id));
  response = { blocked_browser_groups: ["wikipedia", "huggingface_feed"] };
  await events.alarm();
  assert.equal(writes.at(-1).addRules.length, 2);
  response = undefined;
  await events.alarm();
  assert.equal(writes.at(-1).addRules.length, 0);
  assert.deepEqual([...session.blocked], []);
  assert.equal(session.connected, false);
});

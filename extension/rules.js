// One set of RE2-compatible expressions for Chromium's main_frame requests
// and the JS guard on already loaded documents. A query never changes scope.
// https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest
const BROWSER_RULES = [
  {
    id: 1, key: "wikipedia",
    filter: "^https?://([a-z0-9-]+\\.)*wikipedia\\.org(:[0-9]+)?/",
  },
  {
    // https://huggingface.co/changelog/new-home-feed and https://huggingface.co/posts
    id: 2, key: "huggingface_feed",
    filter: "^https?://(www\\.)?huggingface\\.co(:[0-9]+)?/((feed|posts)/?)?([?#]|$)",
  },
  {
    // GitHub separated the feed from its work dashboard.
    // https://github.com/orgs/community/discussions/208952
    // https://github.blog/changelog/2025-09-04-the-dashboard-feed-page-gets-a-refreshed-faster-experience/
    id: 3, key: "github_feed",
    filter: "^https?://(www\\.)?github\\.com(:[0-9]+)?/(feed|dashboard-feed|dashboard/feed)/?([?#]|$)",
  },
];

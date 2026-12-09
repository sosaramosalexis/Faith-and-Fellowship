"use strict";

const SITE_PREFIX = "/Faith-and-Fellowship/";

self.addEventListener("push", (event) => {
  event.waitUntil((async () => {
    let payload = {};
    try { payload = event.data ? event.data.json() : {}; } catch (_) {}
    await self.registration.showNotification(payload.title || "Faith & Fellowship", {
      body: payload.body || "A new reflection is available.",
      icon: SITE_PREFIX + "favicon.svg",
      badge: SITE_PREFIX + "favicon.svg",
      tag: payload.tag || "faith-and-fellowship-new-reflection",
      data: { url: payload.url || SITE_PREFIX }
    });
  })());
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const requested = event.notification.data && event.notification.data.url;
  let target = new URL(SITE_PREFIX, self.location.origin);
  try {
    const candidate = new URL(requested || SITE_PREFIX, self.location.origin);
    if (candidate.origin === self.location.origin &&
        candidate.pathname.startsWith(SITE_PREFIX)) target = candidate;
  } catch (_) {}

  event.waitUntil((async () => {
    const windows = await clients.matchAll({ type: "window", includeUncontrolled: true });
    for (const client of windows) {
      if (client.url.startsWith(self.location.origin + SITE_PREFIX) && "focus" in client) {
        await client.navigate(target.href);
        return client.focus();
      }
    }
    return clients.openWindow(target.href);
  })());
});
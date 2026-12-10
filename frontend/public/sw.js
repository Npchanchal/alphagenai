/* Delivery alerts only. Does not cache or intercept page loads. */
self.addEventListener("push", (event) => {
  let data = { title: "CiteAlpha", body: "A delivery record changed.", url: "/account#delivery" };
  try {
    if (event.data) data = { ...data, ...event.data.json() };
  } catch (e) {
    /* keep the fallback sentence */
  }
  event.waitUntil(
    self.registration.showNotification(data.title || "CiteAlpha", {
      body: data.body || "",
      data: { url: data.url || "/account#delivery" },
    }),
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const url = (event.notification.data && event.notification.data.url) || "/account#delivery";
  event.waitUntil(self.clients.openWindow(url));
});

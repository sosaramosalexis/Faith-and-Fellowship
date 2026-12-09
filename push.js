(() => {
  "use strict";
  const panel = document.getElementById("push-notifications");
  if (!panel) return;

  const enableButton = document.getElementById("push-enable");
  const disableButton = document.getElementById("push-disable");
  const status = document.getElementById("push-status");
  const config = window.FF_PUSH_CONFIG || {};
  const siteOrigin = "https://sosaramosalexis.github.io";

  if (!config.enabled || !config.workerUrl) return;
  let registration;

  const say = (message) => { status.textContent = message; };
  const setBusy = (busy) => {
    enableButton.disabled = busy;
    disableButton.disabled = busy;
  };
  const decodeKey = (value) => {
    const normalized = value.replace(/-/g, "+").replace(/_/g, "/");
    const padded = normalized + "=".repeat((4 - normalized.length % 4) % 4);
    return Uint8Array.from(atob(padded), (character) => character.charCodeAt(0));
  };
  const endpoint = config.workerUrl.replace(/\/$/, "");

  async function getRegistration() {
    if (!("serviceWorker" in navigator) || !("PushManager" in window)) {
      throw new Error("This browser does not support browser push notifications.");
    }
    if (!window.isSecureContext) throw new Error("Notifications require a secure connection.");
    registration = await navigator.serviceWorker.register("/Faith-and-Fellowship/sw.js", {
      scope: "/Faith-and-Fellowship/"
    });
    await navigator.serviceWorker.ready;
    return registration;
  }

  async function refreshState() {
    try {
      const reg = await getRegistration();
      const subscription = await reg.pushManager.getSubscription();
      enableButton.hidden = !!subscription;
      disableButton.hidden = !subscription;
      if (subscription) say("Browser notifications are enabled on this device.");
    } catch (error) {
      say(error.message);
    }
  }

  async function requestJson(path, body) {
    const response = await fetch(endpoint + path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    if (!response.ok) throw new Error("The notification service could not complete that request.");
    return response;
  }

  enableButton.addEventListener("click", async () => {
    setBusy(true);
    try {
      const configResponse = await fetch(endpoint + "/config", { cache: "no-store" });
      if (!configResponse.ok) throw new Error("Notifications are not available right now.");
      const publicConfig = await configResponse.json();
      if (!publicConfig.enabled || !publicConfig.publicKey) {
        throw new Error("Notifications are not open for subscriptions yet.");
      }
      const reg = await getRegistration();
      const permission = await Notification.requestPermission();
      if (permission !== "granted") throw new Error("Notification permission was not granted.");
      let subscription = await reg.pushManager.getSubscription();
      if (!subscription) {
        subscription = await reg.pushManager.subscribe({
          userVisibleOnly: true,
          applicationServerKey: decodeKey(publicConfig.publicKey)
        });
      }
      await requestJson("/subscribe", { subscription: subscription.toJSON() });
      say("You're subscribed on this device. You can turn notifications off here at any time.");
      enableButton.hidden = true;
      disableButton.hidden = false;
    } catch (error) {
      say(error.message || "Could not enable notifications.");
    } finally {
      setBusy(false);
    }
  });

  disableButton.addEventListener("click", async () => {
    setBusy(true);
    try {
      const reg = await getRegistration();
      const subscription = await reg.pushManager.getSubscription();
      if (subscription) {
        await requestJson("/unsubscribe", { endpoint: subscription.endpoint });
        await subscription.unsubscribe();
      }
      say("Notifications have been turned off for this device.");
      enableButton.hidden = false;
      disableButton.hidden = true;
    } catch (error) {
      say(error.message || "Could not turn off notifications. You can also revoke permission in your browser settings.");
    } finally {
      setBusy(false);
    }
  });

  panel.hidden = false;
  refreshState();
})();
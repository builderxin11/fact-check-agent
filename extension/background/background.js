importScripts("../shared/constants.js", "../shared/api.js");

// Click extension icon → open side panel
chrome.sidePanel
  .setPanelBehavior({ openPanelOnActionClick: true })
  .catch(console.error);

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === "verify_text") {
    handleVerify(message.payload, sender.tab);
  }
  return true;
});

async function handleVerify(payload, tab) {
  // Set loading state — side panel reads this on open
  await chrome.storage.session.set({
    verifyPayload: payload,
    verifyStatus: "loading",
    verifyResult: null,
  });

  // Call the backend API
  try {
    const result = await verifyText(payload.text, payload.sourceUrl);

    await chrome.storage.session.set({
      verifyStatus: "done",
      verifyResult: result,
    });

    chrome.runtime.sendMessage({
      action: "verification_result",
      payload: result,
    });
  } catch (err) {
    console.error("Verification failed:", err);

    await chrome.storage.session.set({
      verifyStatus: "error",
      verifyResult: null,
    });

    chrome.runtime.sendMessage({
      action: "verification_error",
      payload: { message: err.message },
    });
  }
}

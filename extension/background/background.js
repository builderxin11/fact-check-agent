// Enable side panel to open on action click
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
  // Store the text for the side panel to read
  await chrome.storage.session.set({
    verifyPayload: payload,
    verifyStatus: "loading",
    verifyResult: null,
  });

  // Open the side panel
  try {
    await chrome.sidePanel.open({ windowId: tab.windowId });
  } catch (err) {
    console.error("Failed to open side panel:", err);
  }

  // Phase 1: Return hardcoded mock data
  // Phase 2+: This will be replaced with a real API call
  const mockResult = getMockResult(payload.text);

  await chrome.storage.session.set({
    verifyStatus: "done",
    verifyResult: mockResult,
  });

  // Notify side panel of the result
  chrome.runtime.sendMessage({
    action: "verification_result",
    payload: mockResult,
  });
}

function getMockResult(text) {
  return {
    id: crypto.randomUUID(),
    original_text: text,
    source_url: null,
    claims: [
      {
        id: crypto.randomUUID(),
        claim: "This is a sample extracted claim from the highlighted text.",
        status: "Supported",
        confidence: 0.92,
        reasoning:
          "Multiple reliable sources confirm this information is accurate.",
        sources: [
          {
            title: "Wikipedia - Example Article",
            url: "https://en.wikipedia.org/wiki/Example",
            snippet: "This is a supporting excerpt from the source...",
          },
        ],
      },
      {
        id: crypto.randomUUID(),
        claim: "Another factual claim extracted for demonstration purposes.",
        status: "Refuted",
        confidence: 0.87,
        reasoning:
          "Available evidence contradicts this claim. The actual figure differs significantly.",
        sources: [
          {
            title: "Nature - Research Paper",
            url: "https://www.nature.com/articles/example",
            snippet: "According to the study, the correct value is...",
          },
          {
            title: "Reuters Fact Check",
            url: "https://www.reuters.com/fact-check/example",
            snippet: "This claim has been rated as false by multiple...",
          },
        ],
      },
      {
        id: crypto.randomUUID(),
        claim: "A third claim that could not be verified with available data.",
        status: "Unverified",
        confidence: 0.45,
        reasoning:
          "Insufficient evidence found to confirm or deny this claim.",
        sources: [],
      },
    ],
    summary: {
      total_claims: 3,
      supported: 1,
      refuted: 1,
      unverified: 1,
    },
    processing_time_ms: 2340,
  };
}

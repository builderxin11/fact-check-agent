const emptyState = document.getElementById("empty-state");
const loadingState = document.getElementById("loading-state");
const resultState = document.getElementById("result-state");
const settingsState = document.getElementById("settings-state");
const settingsToggle = document.getElementById("settings-toggle");

// --- Settings ---
const apiUrlInput = document.getElementById("apiUrl");
const apiKeyInput = document.getElementById("apiKey");
const saveBtn = document.getElementById("save-settings");
const savedMsg = document.getElementById("settings-saved");

settingsToggle.addEventListener("click", () => {
  const isHidden = settingsState.classList.contains("hidden");
  settingsState.classList.toggle("hidden");
  if (isHidden) {
    chrome.storage.sync.get(["apiBaseUrl", "apiKey"], (data) => {
      apiUrlInput.value = data.apiBaseUrl || CONFIG.API_BASE_URL;
      apiKeyInput.value = data.apiKey || "";
    });
  }
});

saveBtn.addEventListener("click", () => {
  const url = apiUrlInput.value.replace(/\/+$/, "");
  const key = apiKeyInput.value.trim();
  chrome.storage.sync.set({ apiBaseUrl: url, apiKey: key }, () => {
    savedMsg.classList.remove("hidden");
    setTimeout(() => savedMsg.classList.add("hidden"), 1500);
  });
});

// --- States ---
function showState(state) {
  emptyState.classList.add("hidden");
  loadingState.classList.add("hidden");
  resultState.classList.add("hidden");

  switch (state) {
    case "empty":
      emptyState.classList.remove("hidden");
      break;
    case "loading":
      loadingState.classList.remove("hidden");
      break;
    case "result":
      resultState.classList.remove("hidden");
      break;
  }
}

function renderResult(result) {
  // Original text
  const originalText = document.getElementById("original-text");
  const displayText =
    result.original_text.length > 200
      ? result.original_text.substring(0, 200) + "..."
      : result.original_text;
  originalText.textContent = `"${displayText}"`;

  // Summary
  const summary = document.getElementById("summary");
  summary.innerHTML = `
    <div class="summary-badge supported">
      <span class="count">${result.summary.supported}</span>
      Supported
    </div>
    <div class="summary-badge refuted">
      <span class="count">${result.summary.refuted}</span>
      Refuted
    </div>
    <div class="summary-badge unverified">
      <span class="count">${result.summary.unverified}</span>
      Unverified
    </div>
  `;

  // Claims
  const container = document.getElementById("claims-container");
  container.innerHTML = "";

  for (const claim of result.claims) {
    const card = document.createElement("div");
    card.className = "claim-card";

    const statusClass = claim.status.toLowerCase();
    const confidencePercent = Math.round(claim.confidence * 100);

    let sourcesHtml = "";
    if (claim.sources && claim.sources.length > 0) {
      const sourceItems = claim.sources
        .map(
          (s) => `
        <li>
          <a class="source-link" href="${s.url}" target="_blank" rel="noopener">${s.title}</a>
          ${s.snippet ? `<div class="source-snippet">${s.snippet}</div>` : ""}
        </li>
      `
        )
        .join("");
      sourcesHtml = `<ul class="sources-list">${sourceItems}</ul>`;
    }

    card.innerHTML = `
      <div class="claim-header">
        <span class="status-badge ${statusClass}">${claim.status}</span>
        <span class="confidence">${confidencePercent}% confidence</span>
      </div>
      <div class="claim-text">${claim.claim}</div>
      <div class="claim-reasoning">${claim.reasoning}</div>
      ${sourcesHtml}
    `;

    container.appendChild(card);
  }

  // Processing time
  const timeEl = document.getElementById("processing-time");
  const seconds = (result.processing_time_ms / 1000).toFixed(1);
  timeEl.textContent = `Verified ${result.summary.total_claims} claim(s) in ${seconds}s`;

  showState("result");
}

// Check storage on load for any pending verification
async function init() {
  const data = await chrome.storage.session.get([
    "verifyStatus",
    "verifyResult",
  ]);

  if (data.verifyStatus === "loading") {
    showState("loading");
  } else if (data.verifyStatus === "done" && data.verifyResult) {
    renderResult(data.verifyResult);
  } else {
    showState("empty");
  }
}

// Listen for new results while panel is open
chrome.runtime.onMessage.addListener((message) => {
  if (message.action === "verification_result") {
    renderResult(message.payload);
  } else if (message.action === "verification_error") {
    showState("empty");
  }
});

// Listen for storage changes (handles the case when panel was already open)
chrome.storage.session.onChanged.addListener((changes) => {
  if (changes.verifyStatus) {
    if (changes.verifyStatus.newValue === "loading") {
      showState("loading");
    }
  }
  if (changes.verifyResult && changes.verifyResult.newValue) {
    renderResult(changes.verifyResult.newValue);
  }
});

init();

const apiUrlInput = document.getElementById("apiUrl");
const apiKeyInput = document.getElementById("apiKey");
const saveBtn = document.getElementById("save");
const statusEl = document.getElementById("status");

// Load saved settings on open
chrome.storage.sync.get(["apiBaseUrl", "apiKey"], (data) => {
  apiUrlInput.value = data.apiBaseUrl || "http://localhost:8000";
  apiKeyInput.value = data.apiKey || "";
});

saveBtn.addEventListener("click", () => {
  const url = apiUrlInput.value.replace(/\/+$/, "");
  const key = apiKeyInput.value.trim();
  chrome.storage.sync.set({ apiBaseUrl: url, apiKey: key }, () => {
    statusEl.style.display = "block";
    setTimeout(() => {
      statusEl.style.display = "none";
    }, 1500);
  });
});

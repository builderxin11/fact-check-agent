async function getApiSettings() {
  const data = await chrome.storage.sync.get(["apiBaseUrl", "apiKey"]);
  return {
    baseUrl: data.apiBaseUrl || CONFIG.API_BASE_URL,
    apiKey: data.apiKey || "",
  };
}

async function verifyText(text, sourceUrl) {
  const { baseUrl, apiKey } = await getApiSettings();
  const url = `${baseUrl}${CONFIG.API_VERIFY_ENDPOINT}`;

  const headers = { "Content-Type": "application/json" };
  if (apiKey) {
    headers["x-api-key"] = apiKey;
  }

  const response = await fetch(url, {
    method: "POST",
    headers,
    body: JSON.stringify({
      text: text,
      source_url: sourceUrl || null,
    }),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`API error (${response.status}): ${error}`);
  }

  return response.json();
}

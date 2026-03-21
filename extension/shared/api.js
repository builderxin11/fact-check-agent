async function verifyText(text, sourceUrl) {
  const url = `${CONFIG.API_BASE_URL}${CONFIG.API_VERIFY_ENDPOINT}`;

  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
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

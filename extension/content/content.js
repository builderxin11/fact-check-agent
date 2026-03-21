(() => {
  let tooltip = null;
  let cachedText = "";
  let cachedUrl = "";

  function removeTooltip() {
    if (tooltip) {
      tooltip.remove();
      tooltip = null;
    }
    cachedText = "";
  }

  function createTooltip(x, y, selectedText) {
    removeTooltip();

    cachedText = selectedText;
    cachedUrl = window.location.href;

    tooltip = document.createElement("div");
    tooltip.id = "fact-checker-tooltip";
    tooltip.textContent = "Verify";

    // Position near the selection
    tooltip.style.left = `${x}px`;
    tooltip.style.top = `${y + window.scrollY + 8}px`;

    tooltip.addEventListener("mousedown", (e) => {
      // Prevent this click from clearing the selection
      e.preventDefault();
    });

    tooltip.addEventListener("click", (e) => {
      e.stopPropagation();
      e.preventDefault();

      if (!cachedText) return;

      chrome.runtime.sendMessage({
        action: MESSAGES.VERIFY_TEXT,
        payload: {
          text: cachedText,
          sourceUrl: cachedUrl,
        },
      });

      removeTooltip();
    });

    document.body.appendChild(tooltip);
  }

  document.addEventListener("mouseup", (e) => {
    // Ignore clicks on our own tooltip
    if (e.target.id === "fact-checker-tooltip") return;

    const selection = window.getSelection();
    const selectedText = selection.toString().trim();

    if (selectedText.length < 10) {
      removeTooltip();
      return;
    }

    const range = selection.getRangeAt(0);
    const rect = range.getBoundingClientRect();
    createTooltip(rect.left + rect.width / 2 - 35, rect.bottom, selectedText);
  });

  // Dismiss tooltip when clicking elsewhere
  document.addEventListener("mousedown", (e) => {
    if (e.target.id !== "fact-checker-tooltip") {
      removeTooltip();
    }
  });
})();

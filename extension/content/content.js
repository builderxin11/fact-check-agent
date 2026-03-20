(() => {
  let tooltip = null;

  function removeTooltip() {
    if (tooltip) {
      tooltip.remove();
      tooltip = null;
    }
  }

  function createTooltip(x, y) {
    removeTooltip();

    tooltip = document.createElement("div");
    tooltip.id = "fact-checker-tooltip";
    tooltip.textContent = "Verify";

    // Position near the selection
    tooltip.style.left = `${x}px`;
    tooltip.style.top = `${y + window.scrollY + 8}px`;

    tooltip.addEventListener("click", (e) => {
      e.stopPropagation();
      e.preventDefault();

      const selectedText = window.getSelection().toString().trim();
      if (!selectedText) return;

      chrome.runtime.sendMessage({
        action: MESSAGES.VERIFY_TEXT,
        payload: {
          text: selectedText,
          sourceUrl: window.location.href,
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
    createTooltip(rect.left + rect.width / 2 - 35, rect.bottom);
  });

  // Dismiss tooltip when clicking elsewhere
  document.addEventListener("mousedown", (e) => {
    if (e.target.id !== "fact-checker-tooltip") {
      removeTooltip();
    }
  });
})();

(() => {
  const prompt = document.getElementById("profile-prompt");
  if (!prompt) return;

  const intervalMs = 5 * 60 * 1000;
  const showPrompt = () => {
    if (document.visibilityState === "visible") prompt.hidden = false;
  };

  prompt.querySelector(".profile-prompt-close").addEventListener("click", () => {
    prompt.hidden = true;
  });
  showPrompt();
  window.setInterval(showPrompt, intervalMs);
})();

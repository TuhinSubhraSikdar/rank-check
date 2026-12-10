document.querySelectorAll("[data-job-progress]").forEach((container) => {
  const progress = container.querySelector("progress");
  const count = container.querySelector("[data-progress-count]");
  const status = container.querySelector("[data-progress-status]");
  const currentStatus = status.textContent.trim().toUpperCase();

  if (currentStatus === "COMPLETED" || currentStatus === "CANCELLED") return;

  const timer = window.setInterval(async () => {
    if (document.hidden) return;
    try {
      const response = await fetch(container.dataset.progressUrl, {
        credentials: "same-origin",
        cache: "no-store",
      });
      if (!response.ok) return;
      const job = await response.json();
      progress.value = job.completed;
      progress.max = job.total;
      count.textContent = `${job.completed} of ${job.total} checks finished`;
      status.textContent = job.status.toLowerCase();
      if (job.status === "COMPLETED" || job.status === "CANCELLED") {
        window.clearInterval(timer);
        window.location.reload();
      }
    } catch {
      // Keep the last known progress when the connection is unavailable.
    }
  }, 10000);
});

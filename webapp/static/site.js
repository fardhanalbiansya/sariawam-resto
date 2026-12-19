const queuePanel = document.querySelector('[data-queue-url]');
if (queuePanel) {
  const refresh = async () => {
    if (document.hidden) return;
    try {
      const response = await fetch(queuePanel.dataset.queueUrl);
      if (!response.ok) return;
      const data = await response.json();
      queuePanel.querySelector('[data-first]').textContent = data.first ? `#${String(data.first).padStart(3, '0')}` : '—';
      queuePanel.querySelector('[data-count]').textContent = data.count;
    } catch { /* Keep the last displayed queue state until the next refresh. */ }
  };
  setInterval(refresh, 15000);
  document.addEventListener('visibilitychange', refresh);
}

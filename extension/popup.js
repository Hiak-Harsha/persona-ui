const apiUrlEl = document.getElementById("apiUrl");
const apiKeyEl = document.getElementById("apiKey");
const titleEl = document.getElementById("title");
const categoryEl = document.getElementById("category");
const captureBtn = document.getElementById("captureBtn");
const statusEl = document.getElementById("status");

chrome.storage.local.get(["puiApiUrl", "puiApiKey"], (res) => {
  if (res.puiApiUrl) apiUrlEl.value = res.puiApiUrl;
  if (res.puiApiKey) apiKeyEl.value = res.puiApiKey;
});

chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
  if (tabs[0]?.title && !titleEl.value) {
    titleEl.value = tabs[0].title.slice(0, 80);
  }
});

captureBtn.addEventListener("click", async () => {
  const apiUrl = apiUrlEl.value.trim().replace(/\/$/, "");
  const apiKey = apiKeyEl.value.trim();
  const title = titleEl.value.trim() || "Captured Reference";
  const category = categoryEl.value;

  if (!apiKey) {
    statusEl.textContent = "Error: Enter your PERSONA UI API key.";
    return;
  }

  chrome.storage.local.set({ puiApiUrl: apiUrl, puiApiKey: apiKey });
  statusEl.textContent = "Capturing active tab...";

  try {
    const dataUrl = await chrome.tabs.captureVisibleTab(null, { format: "png" });
    const blob = await (await fetch(dataUrl)).blob();

    const fd = new FormData();
    fd.append("title", title);
    fd.append("category", category);
    fd.append("collection_name", "Browser Captures");
    fd.append("file", blob, "capture.png");

    const resp = await fetch(`${apiUrl}/api/v1/references/upload`, {
      method: "POST",
      headers: { "X-API-Key": apiKey },
      body: fd,
    });
    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status}`);
    }
    const created = await resp.json();
    statusEl.textContent = `Saved! Confidence: ${Math.round((created.dna?.overall_confidence || 0.7) * 100)}%`;
  } catch (err) {
    statusEl.textContent = `Failed: ${err.message}`;
  }
});

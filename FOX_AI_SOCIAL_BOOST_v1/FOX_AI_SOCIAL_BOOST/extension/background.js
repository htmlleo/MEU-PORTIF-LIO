chrome.action.onClicked.addListener(async (tab) => {
  if (tab.id) {
    chrome.tabs.sendMessage(tab.id, { type: "FOX_TOGGLE_PANEL" });
  }
});

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {

  if (message?.type === "FOX_OLLAMA_GENERATE") {
    (async () => {
      try {
        const model = message.model || "qwen2.5:3b";
        const response = await fetch("http://127.0.0.1:11434/api/generate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            model,
            prompt: message.prompt,
            stream: false,
            format: "json",
            options: { temperature: 0.7 }
          })
        });

        if (!response.ok) {
          throw new Error(`Ollama respondeu HTTP ${response.status}`);
        }

        const data = await response.json();
        sendResponse({ ok: true, response: data.response });
      } catch (error) {
        sendResponse({ ok: false, error: String(error) });
      }
    })();

    return true;
  }

  if (message?.type === "FOX_GET_TRENDS") {
    (async () => {
      try {
        const response = await fetch(
          "https://trends.google.com/trending/rss?geo=BR"
        );

        if (!response.ok) {
          throw new Error(`Google Trends respondeu HTTP ${response.status}`);
        }

        const xml = await response.text();
        sendResponse({ ok: true, xml });
      } catch (error) {
        sendResponse({ ok: false, error: String(error) });
      }
    })();

    return true;
  }
});

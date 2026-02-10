(function () {
  const root = document.createElement("div");
  root.id = "college-chatbot-widget";
  root.innerHTML = `
    <style>
      #college-chatbot-widget { position: fixed; bottom: 20px; right: 20px; font-family: Arial, sans-serif; z-index: 9999; }
      #cb-toggle { background:#0f4c81;color:#fff;border:none;padding:10px 14px;border-radius:24px;cursor:pointer; }
      #cb-panel { display:none; width:340px; height:460px; background:#fff; border:1px solid #ddd; border-radius:12px; box-shadow:0 8px 20px rgba(0,0,0,.2); overflow:hidden; }
      #cb-messages { height:360px; overflow:auto; padding:12px; font-size:14px; }
      #cb-form { display:flex; border-top:1px solid #eee; }
      #cb-input { flex:1; border:none; padding:12px; }
      #cb-submit { border:none; background:#0f4c81; color:#fff; padding:0 16px; }
      .msg { margin-bottom:10px; }
      .bot { color:#213547; }
      .user { text-align:right; color:#0f4c81; }
    </style>
    <button id="cb-toggle">Ask College Bot</button>
    <div id="cb-panel">
      <div id="cb-messages"><div class="msg bot">Hi! Ask about college information from approved website content.</div></div>
      <form id="cb-form">
        <input id="cb-input" placeholder="Ask a question..." />
        <button id="cb-submit" type="submit">Send</button>
      </form>
    </div>
  `;
  document.body.appendChild(root);

  const panel = root.querySelector("#cb-panel");
  const toggle = root.querySelector("#cb-toggle");
  const form = root.querySelector("#cb-form");
  const input = root.querySelector("#cb-input");
  const messages = root.querySelector("#cb-messages");

  const apiBase = window.COLLEGE_CHATBOT_API || "http://localhost:8000";

  toggle.onclick = () => {
    panel.style.display = panel.style.display === "none" || !panel.style.display ? "block" : "none";
  };

  form.onsubmit = async (e) => {
    e.preventDefault();
    const question = input.value.trim();
    if (!question) return;

    messages.innerHTML += `<div class="msg user">${question}</div>`;
    input.value = "";

    try {
      const res = await fetch(`${apiBase}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await res.json();
      const source = data.sources?.[0]?.url ? `<div><small>Source: ${data.sources[0].url}</small></div>` : "";
      messages.innerHTML += `<div class="msg bot">${data.answer}${source}</div>`;
    } catch (err) {
      messages.innerHTML += `<div class="msg bot">The chatbot is temporarily unavailable.</div>`;
    }
    messages.scrollTop = messages.scrollHeight;
  };
})();

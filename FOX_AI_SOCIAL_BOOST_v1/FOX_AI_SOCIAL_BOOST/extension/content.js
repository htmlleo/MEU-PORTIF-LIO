
(() => {
  if (window.__FOX_AI_SOCIAL_BOOST__) return;
  window.__FOX_AI_SOCIAL_BOOST__ = true;

  const state = {
    target: null,
    lastResult: null,
    trends: []
  };

  const $ = (id) => document.getElementById(id);

  // Localiza o campo de publicação do Facebook
  function findComposer() {
    const active = document.activeElement;

    if (active && (active.isContentEditable || active.tagName === "TEXTAREA")) {
      return active;
    }

    const candidates = [
      ...document.querySelectorAll(
        '[contenteditable="true"], textarea'
      )
    ];

    return candidates.find(el => {
      const rect = el.getBoundingClientRect();

      return (
        rect.width > 0 &&
        rect.height > 0 &&
        rect.bottom > 0 &&
        rect.top < innerHeight
      );
    }) || null;
  }

  function readText(el) {
    if (!el) return "";

    return (
      el.innerText ||
      el.value ||
      el.textContent ||
      ""
    ).trim();
  }

  // Preenche o campo sem clicar em Publicar
  function setText(el, text) {
    if (!el) {
      throw new Error(
        "Clique primeiro no campo de publicação do Facebook."
      );
    }

    el.focus();

    if (
      el.tagName === "TEXTAREA" ||
      el.tagName === "INPUT"
    ) {
      const descriptor = Object.getOwnPropertyDescriptor(
        Object.getPrototypeOf(el),
        "value"
      );

      if (descriptor?.set) {
        descriptor.set.call(el, text);
      } else {
        el.value = text;
      }
    } else {
      el.replaceChildren(
        document.createTextNode(text)
      );
    }

    el.dispatchEvent(
      new InputEvent("input", {
        bubbles: true,
        inputType: "insertText",
        data: text
      })
    );

    el.dispatchEvent(
      new Event("change", { bubbles: true })
    );
  }

  // Cria o painel FOX
  function mount() {
    if ($("fox-ai-panel")) return;

    const panel = document.createElement("section");

    panel.id = "fox-ai-panel";

    panel.innerHTML = `
      <header class="fox-head">
        <div>
          <strong>FOX AI SOCIAL BOOST</strong>
          <small>Seu copiloto de conteúdo</small>
        </div>
        <button id="fox-close" title="Fechar">×</button>
      </header>

      <div class="fox-body">

        <label>Modelo Ollama</label>

        <div class="fox-inline">
          <input id="fox-model" value="qwen2.5:3b" />
          <button id="fox-test" class="fox-secondary">
            Testar
          </button>
        </div>

        <div id="fox-status" class="fox-status">
          Aguardando conexão com Ollama...
        </div>

        <label>Contexto do conteúdo</label>

        <textarea
          id="fox-context"
          rows="3"
          placeholder="Ex.: Family Guy, humor, cena inesperada..."
        ></textarea>

        <label>Texto atual da publicação</label>

        <textarea
          id="fox-source"
          rows="4"
          placeholder="Cole sua legenda ou selecione o campo de publicação."
        ></textarea>

        <div class="fox-actions">
          <button id="fox-analyze">
            Melhorar com IA
          </button>

          <button id="fox-trends" class="fox-secondary">
            Pesquisar tendências
          </button>
        </div>

        <div id="fox-trends-box" class="fox-result"></div>

        <label>Resultado sugerido</label>

        <div id="fox-output" class="fox-result">
          As sugestões aparecerão aqui.
        </div>

        <button
          id="fox-apply"
          class="fox-apply"
          disabled
        >
          Aplicar texto no campo do Facebook
        </button>

        <p class="fox-note">
          O FOX preenche o texto, mas nunca clica em Publicar.
          Revise tudo antes de postar.
        </p>

      </div>
    `;

    document.documentElement.appendChild(panel);

    $("fox-close").onclick = () => {
      panel.classList.remove("fox-open");
    };

    $("fox-test").onclick = testOllama;
    $("fox-analyze").onclick = analyze;
    $("fox-trends").onclick = loadTrends;
    $("fox-apply").onclick = applyResult;

    // Identifica o campo de publicação selecionado
    document.addEventListener(
      "focusin",
      (event) => {
        const el = event.target;

        if (
          el?.isContentEditable ||
          el?.tagName === "TEXTAREA"
        ) {
          if (el.closest("#fox-ai-panel")) return;

          state.target = el;

          const current = readText(el);

          if (current) {
            $("fox-source").value = current;
          }
        }
      },
      true
    );
  }

  // Atualiza mensagens do painel
  function status(message, bad = false) {
    $("fox-status").textContent = message;

    $("fox-status").classList.toggle(
      "fox-error",
      bad
    );
  }

  // COMUNICAÇÃO COM O OLLAMA PELO BACKGROUND
  async function ollamaGenerate(prompt) {
    const model =
      $("fox-model").value.trim() ||
      "qwen2.5:3b";

    const result = await chrome.runtime.sendMessage({
      type: "FOX_OLLAMA_GENERATE",
      model: model,
      prompt: prompt
    });

    if (!result || !result.ok) {
      throw new Error(
        result?.error ||
        "Falha na comunicação com o Ollama."
      );
    }

    try {
      return JSON.parse(result.response);
    } catch {
      throw new Error(
        "O Ollama respondeu, mas não retornou JSON válido."
      );
    }
  }

  // Testa a conexão
  async function testOllama() {
    const button = $("fox-test");

    button.disabled = true;

    status("Testando conexão com a IA local...");

    try {
      await ollamaGenerate(
        'Responda somente JSON válido: {"status":"conectado"}'
      );

      status(
        "Ollama conectado! Modelo respondeu corretamente."
      );

    } catch (error) {
      status(error.message, true);

    } finally {
      button.disabled = false;
    }
  }

  // Analisa e melhora o conteúdo
  async function analyze() {
    const source = $("fox-source").value.trim();
    const context = $("fox-context").value.trim();

    if (!source && !context) {
      status(
        "Cole uma legenda ou descreva o conteúdo.",
        true
      );

      return;
    }

    $("fox-analyze").disabled = true;

    status("A IA está analisando seu conteúdo...");

    try {
      const prompt = `
Você é o FOX AI SOCIAL BOOST, um estrategista
especializado em conteúdo para Facebook Reels no Brasil.

Sua missão é melhorar publicações para aumentar
o interesse real do público, retenção e compartilhamentos.

REGRAS:
- Escreva em português brasileiro.
- Crie um gancho forte e curto.
- Desperte curiosidade sem enganar.
- Não invente informações sobre vídeos ou filmes.
- Evite hashtags genéricas e excessivas.
- Não prometa viralização.
- Não sugira comentários ou seguidores falsos.
- Preserve o contexto original.

CONTEXTO:
${context || "Não informado"}

TEXTO ORIGINAL:
${source || "Criar uma legenda com base no contexto."}

Retorne somente JSON válido com estas chaves:

{
  "hook": "gancho inicial",
  "title": "título chamativo",
  "caption": "legenda pronta",
  "hashtags": ["#hashtag1", "#hashtag2"],
  "video_edits": [
    "sugestão de edição"
  ],
  "reasoning": "justificativa breve"
}
`;

      const result = await ollamaGenerate(prompt);

      state.lastResult = result;

      const output = [
        `GANCHO: ${result.hook || ""}`,

        `TÍTULO: ${result.title || ""}`,

        `LEGENDA: ${result.caption || ""}`,

        `HASHTAGS: ${
          Array.isArray(result.hashtags)
            ? result.hashtags.join(" ")
            : ""
        }`,

        `IDEIAS DE EDIÇÃO: ${
          Array.isArray(result.video_edits)
            ? result.video_edits.join(" | ")
            : ""
        }`,

        `POR QUE: ${result.reasoning || ""}`
      ].join("\n\n");

      $("fox-output").textContent = output;

      $("fox-apply").disabled = false;

      status(
        "Análise concluída! Revise a sugestão."
      );

    } catch (error) {
      status(error.message, true);

    } finally {
      $("fox-analyze").disabled = false;
    }
  }

  // Pesquisa tendências do Google Brasil
  async function loadTrends() {
    $("fox-trends").disabled = true;

    $("fox-trends-box").textContent =
      "Consultando tendências do Google Brasil...";

    try {
      const result = await chrome.runtime.sendMessage({
        type: "FOX_GET_TRENDS"
      });

      if (!result?.ok) {
        throw new Error(
          result?.error ||
          "Não foi possível consultar tendências."
        );
      }

      const xml = new DOMParser().parseFromString(
        result.xml,
        "text/xml"
      );

      const items = [
        ...xml.querySelectorAll("item")
      ]
        .slice(0, 12)
        .map(item => ({
          title: item.querySelector("title")
            ?.textContent?.trim(),

          traffic: item.querySelector(
            "ht\\:approx_traffic, approx_traffic"
          )?.textContent?.trim()
        }))
        .filter(item => item.title);

      state.trends = items;

      $("fox-trends-box").textContent = items.length
        ? "TENDÊNCIAS DO GOOGLE BRASIL\n" +
          items.map((item, index) =>
            `${index + 1}. ${item.title}${
              item.traffic
                ? " — " + item.traffic
                : ""
            }`
          ).join("\n")
        : "Nenhuma tendência legível foi encontrada.";

      if (items.length) {
        const trendContext = items
          .slice(0, 8)
          .map(item => item.title)
          .join(", ");

        $("fox-context").value +=
          ($("fox-context").value ? "\n" : "") +
          "Tendências para avaliar, somente se relacionadas ao vídeo: " +
          trendContext;
      }

      status(
        "Radar atualizado. Avalie a relação com seu conteúdo."
      );

    } catch (error) {
      $("fox-trends-box").textContent =
        "Falha ao consultar tendências: " +
        error.message;

      status(
        "Não foi possível atualizar o radar.",
        true
      );

    } finally {
      $("fox-trends").disabled = false;
    }
  }

  // Aplica o texto somente após solicitação do usuário
  function applyResult() {
    if (!state.lastResult) return;

    const result = state.lastResult;

    const text = [
      result.title,
      result.caption,
      Array.isArray(result.hashtags)
        ? result.hashtags.join(" ")
        : ""
    ]
      .filter(Boolean)
      .join("\n\n");

    const target =
      state.target ||
      findComposer();

    if (!target) {
      status(
        "Clique primeiro no campo de publicação do Facebook.",
        true
      );

      return;
    }

    try {
      setText(target, text);

      status(
        "Texto aplicado! Revise antes de publicar."
      );

    } catch (error) {
      status(error.message, true);
    }
  }

  // Recebe comandos da extensão
  chrome.runtime.onMessage.addListener(
    (message) => {
      if (message?.type === "FOX_TOGGLE_PANEL") {
        mount();

        $("fox-ai-panel").classList.toggle(
          "fox-open"
        );
      }
    }
  );

  // Inicializa o painel
  mount();

  $("fox-ai-panel").classList.add("fox-open");

})();

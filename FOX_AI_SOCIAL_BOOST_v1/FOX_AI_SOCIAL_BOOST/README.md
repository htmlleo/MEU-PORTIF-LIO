# FOX AI SOCIAL BOOST — Extensão Chrome v1.0

Copiloto de IA local para Facebook. Usa Ollama no próprio computador e consulta um feed público do Google Trends Brasil.

## Recursos
- Painel lateral dentro do Facebook.
- Conexão com Ollama em `http://localhost:11434`.
- Modelo configurável (padrão `qwen2.5:3b`).
- Gera gancho, título, legenda, hashtags e sugestões de edição.
- Consulta tendências públicas do Google Trends Brasil.
- Aplica o texto sugerido no campo de publicação quando solicitado.

## Limites
- Não publica sozinho nem clica em botões do Facebook.
- Não automatiza curtidas, comentários, seguidores ou visualizações.
- Tendências são sinais de interesse, não garantias de viralização.
- A interface do Facebook muda frequentemente; a detecção do campo pode exigir ajustes.

## Requisitos
- Google Chrome ou Chromium.
- Ollama instalado e em execução.
- Modelo local: `ollama pull qwen2.5:3b`

## Instalação
1. Abra o PowerShell e execute `ollama serve` se o Ollama não estiver rodando.
2. Execute `ollama pull qwen2.5:3b` uma vez.
3. No Chrome, abra `chrome://extensions`.
4. Ative **Modo do desenvolvedor**.
5. Clique em **Carregar sem compactação**.
6. Selecione a pasta `extension` extraída deste ZIP.
7. Abra ou atualize `https://www.facebook.com/`.

## Uso
1. Clique no campo de publicação do Facebook ou cole a legenda no FOX.
2. Informe o contexto do vídeo.
3. Clique em **Pesquisar tendências**.
4. Clique em **Melhorar com IA**.
5. Clique em **Aplicar texto no campo do Facebook**.
6. Revise e publique manualmente.

## Privacidade
A geração de texto é enviada somente ao Ollama local (`localhost`). A consulta de tendências acessa o feed público do Google Trends. Não há API de IA em nuvem.

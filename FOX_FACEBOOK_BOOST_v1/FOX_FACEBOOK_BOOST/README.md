# FOX FACEBOOK BOOST

Painel local em Python para acompanhar conteúdo, importar relatórios do Meta Business Suite,
registrar métricas manualmente, comparar Reels/vídeos e gerar recomendações editoriais.

## Requisitos
- Windows 10/11
- Python 3.10 ou superior

## Instalação
1. Extraia o ZIP em uma pasta.
2. Abra o terminal nessa pasta.
3. Execute:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   py main.py
   ```

## Como começar
- Aba **Conteúdos**: registre cada Reel/post e seu tipo de presença (Página ou Perfil profissional).
- Aba **Métricas**: registre números manualmente ou importe CSV.
- Aba **Análises**: compare visualizações, alcance, interações e taxa de engajamento.
- Aba **Estratégias**: receba sugestões com base nos dados cadastrados.

## Importação CSV
O CSV deve conter cabeçalhos equivalentes a:
`data,tipo_conta,titulo,formato,visualizacoes,alcance,curtidas,comentarios,compartilhamentos,seguidores_ganhos,receita`

Exemplo:
`2026-11-29,Pagina,"Cena engraçada",Reel,12000,8500,640,52,110,18,1.25`

Aceita CSV separado por vírgula ou ponto e vírgula. Valores monetários devem usar ponto decimal.

## API da Meta
A integração é opcional e fica restrita às permissões oficialmente concedidas.
Para configurar:
1. Crie um aplicativo no Meta for Developers.
2. Solicite as permissões adequadas e obtenha um token de acesso de Página.
3. Copie `.env.example` para `.env` e preencha `META_PAGE_ID` e `META_PAGE_ACCESS_TOKEN`.
4. Use a aba **Integração Meta** para testar a leitura de informações básicas e Insights.

A disponibilidade de métricas depende do tipo de conta, permissões, versão da API e elegibilidade da Página. Perfil profissional não é tratado automaticamente como Página.

## Privacidade e segurança
- Banco local em `data/fox_boost.db`.
- Não compartilhe tokens. O token fica em `.env`, que não deve ser enviado a terceiros.
- Não há automação de curtidas, comentários, seguidores ou visualizações.
- Não há promessa de viralização: recomendações são hipóteses baseadas nos resultados registrados.

## Observação
Esta é a versão inicial funcional (MVP). A API da Meta pode exigir revisão do aplicativo e permissões avançadas.

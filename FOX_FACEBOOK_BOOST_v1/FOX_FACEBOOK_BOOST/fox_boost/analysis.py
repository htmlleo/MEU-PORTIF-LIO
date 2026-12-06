from .db import all_metrics, top_content

def recommendations():
    rows = all_metrics()
    if not rows:
        return ["Cadastre conteúdos e métricas ou importe um CSV para receber recomendações baseadas nos seus resultados."]
    views = [r["views"] for r in rows]
    avg = sum(views) / len(views)
    best = max(rows, key=lambda r: r["views"])
    engagement = []
    for r in rows:
        if r["reach"] > 0:
            rate = (r["likes"] + r["comments"] + r["shares"]) / r["reach"] * 100
            engagement.append((rate, r))
    tips = [
        f"Média registrada: {avg:,.0f} visualizações por conteúdo ({len(rows)} registros).".replace(",", "."),
        f"Seu conteúdo com mais visualizações é “{best['title']}” ({best['views']:,} views).".replace(",", "."),
        "Compare conteúdos do mesmo formato e período para evitar conclusões injustas.",
        "Teste um gancho visual ou uma pergunta forte nos primeiros 1–3 segundos e compare a retenção, quando esse dado estiver disponível.",
        "Priorize conteúdo original ou com direitos de uso; evite republicações sem transformação ou autorização."
    ]
    if engagement:
        rate, item = max(engagement, key=lambda x: x[0])
        tips.insert(2, f"Maior taxa de interação registrada: {rate:.2f}% em “{item['title']}”.")
    if len(rows) >= 5:
        low = sum(1 for v in views if v < avg * 0.5)
        tips.append(f"{low} de {len(rows)} conteúdos ficaram abaixo de metade da sua média. Revise tema, abertura, duração e compartilhamentos.")
    return tips

def top_rows():
    return top_content()

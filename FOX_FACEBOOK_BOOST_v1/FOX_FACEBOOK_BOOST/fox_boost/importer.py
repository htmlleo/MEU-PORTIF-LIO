import csv
from datetime import datetime
from .db import add_metric

ALIASES = {
    "data": ["data", "date"],
    "tipo_conta": ["tipo_conta", "conta", "account_type"],
    "titulo": ["titulo", "título", "title", "nome"],
    "formato": ["formato", "format", "tipo"],
    "visualizacoes": ["visualizacoes", "visualizações", "views", "reproducoes", "reproduções"],
    "alcance": ["alcance", "reach"],
    "curtidas": ["curtidas", "likes", "reacoes", "reações"],
    "comentarios": ["comentarios", "comentários", "comments"],
    "compartilhamentos": ["compartilhamentos", "shares"],
    "seguidores_ganhos": ["seguidores_ganhos", "seguidores", "follows"],
    "receita": ["receita", "ganhos", "revenue", "earnings"],
}
def norm(s):
    return (s or "").strip().lower().replace(" ", "_")

def num(v, cast=int):
    v = (v or "0").strip().replace("R$", "").replace(" ", "")
    if not v: return cast(0)
    if cast is int:
        return int(float(v.replace(",", ".")))
    return float(v.replace(",", "."))

def import_csv(path):
    imported = 0
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096); f.seek(0)
        try: dialect = csv.Sniffer().sniff(sample, delimiters=",;")
        except csv.Error: dialect = csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        if not reader.fieldnames:
            raise ValueError("O CSV não possui cabeçalhos.")
        lookup = {norm(h): h for h in reader.fieldnames}
        mapped = {}
        for target, names in ALIASES.items():
            for n in names:
                if norm(n) in lookup:
                    mapped[target] = lookup[norm(n)]
                    break
        required = ["data", "titulo", "visualizacoes"]
        missing = [x for x in required if x not in mapped]
        if missing:
            raise ValueError("Colunas obrigatórias ausentes: " + ", ".join(missing))
        for r in reader:
            date = (r.get(mapped["data"]) or "").strip()
            # Normaliza datas ISO ou DD/MM/AAAA
            for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
                try:
                    date = datetime.strptime(date[:10], fmt).strftime("%Y-%m-%d"); break
                except ValueError: pass
            get = lambda k, default="": (r.get(mapped[k]) if k in mapped else default) or default
            account = get("tipo_conta", "Pagina")
            account = "Perfil profissional" if "perfil" in account.lower() else "Pagina"
            row = (None, date, account, get("titulo", "Sem título"),
                   get("formato", "Reel"), num(get("visualizacoes")),
                   num(get("alcance")), num(get("curtidas")), num(get("comentarios")),
                   num(get("compartilhamentos")), num(get("seguidores_ganhos")),
                   num(get("receita"), float), "csv")
            add_metric(row); imported += 1
    return imported

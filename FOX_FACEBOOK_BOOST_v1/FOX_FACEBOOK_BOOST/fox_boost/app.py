import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from .db import init_db, add_content, add_metric, totals, all_metrics
from .importer import import_csv
from .analysis import recommendations, top_rows
from .meta_api import get_page_info, get_page_insights

BG = "#101820"
PANEL = "#182631"
ACCENT = "#35c98b"
TEXT = "#edf4f7"

class FoxApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("FOX FACEBOOK BOOST | Inteligência de Conteúdo")
        self.geometry("1120x760")
        self.minsize(960, 650)
        self.configure(bg=BG)
        self.style = ttk.Style(self)
        try: self.style.theme_use("clam")
        except tk.TclError: pass
        self.style.configure("TFrame", background=BG)
        self.style.configure("Panel.TFrame", background=PANEL)
        self.style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        self.style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground=ACCENT)
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        self.style.configure("Treeview", rowheight=27, font=("Segoe UI", 9))
        self.style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        self._build()

    def _build(self):
        header = ttk.Frame(self, padding=(22, 18))
        header.pack(fill="x")
        ttk.Label(header, text="FOX FACEBOOK BOOST", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Painel inteligente de conteúdo, desempenho e monetização").pack(anchor="w", pady=(3,0))
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=18, pady=(0,18))
        self.dashboard = ttk.Frame(self.tabs, padding=16)
        self.content_tab = ttk.Frame(self.tabs, padding=16)
        self.metrics_tab = ttk.Frame(self.tabs, padding=16)
        self.analysis_tab = ttk.Frame(self.tabs, padding=16)
        self.meta_tab = ttk.Frame(self.tabs, padding=16)
        for tab, name in [(self.dashboard,"Visão geral"),(self.content_tab,"Conteúdos"),
                          (self.metrics_tab,"Métricas / Importação"),(self.analysis_tab,"Análises"),
                          (self.meta_tab,"Integração Meta")]:
            self.tabs.add(tab, text=name)
        self._dashboard_ui(); self._content_ui(); self._metrics_ui(); self._analysis_ui(); self._meta_ui()
        self.refresh()

    def card(self, parent, title, variable):
        box = ttk.Frame(parent, style="Panel.TFrame", padding=14)
        ttk.Label(box, text=title, background=PANEL, foreground="#b8c8d0").pack(anchor="w")
        ttk.Label(box, textvariable=variable, background=PANEL, foreground=ACCENT,
                  font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(7,0))
        return box

    def _dashboard_ui(self):
        ttk.Label(self.dashboard, text="Resumo dos dados cadastrados", font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(0,14))
        grid = ttk.Frame(self.dashboard); grid.pack(fill="x")
        self.kpis = {k: tk.StringVar(value="0") for k in ["views","reach","posts","follows","revenue","engagement"]}
        labels = [("Visualizações","views"),("Alcance","reach"),("Conteúdos","posts"),
                  ("Seguidores ganhos","follows"),("Receita registrada","revenue"),("Interações / alcance","engagement")]
        for i,(label,key) in enumerate(labels):
            c = self.card(grid,label,self.kpis[key]); c.grid(row=i//3,column=i%3,sticky="nsew",padx=5,pady=5)
            grid.columnconfigure(i%3,weight=1)
        ttk.Label(self.dashboard, text="Conteúdos com maior número de visualizações",
                  font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(22,8))
        self.top_tree = self._tree(self.dashboard, ("title","account","views","reach","shares"),
                                   ("Conteúdo","Origem","Views","Alcance","Compartilhamentos"))
        self.top_tree.pack(fill="both",expand=True)

    def _content_ui(self):
        ttk.Label(self.content_tab,text="Cadastrar conteúdo",font=("Segoe UI",15,"bold")).pack(anchor="w",pady=(0,12))
        form=ttk.Frame(self.content_tab); form.pack(fill="x")
        self.c_date=tk.StringVar(value=date.today().isoformat())
        self.c_account=tk.StringVar(value="Página")
        self.c_title=tk.StringVar()
        self.c_format=tk.StringVar(value="Reel")
        self.c_notes=tk.StringVar()
        self._field(form,"Data (AAAA-MM-DD)",self.c_date,0,0)
        self._combo(form,"Tipo de conta",self.c_account,["Página","Perfil profissional"],0,2)
        self._field(form,"Título / identificação",self.c_title,1,0,wide=True)
        self._combo(form,"Formato",self.c_format,["Reel","Vídeo","Imagem","Texto","Story"],2,0)
        self._field(form,"Observações",self.c_notes,2,2,wide=True)
        ttk.Button(form,text="Salvar conteúdo",command=self.save_content).grid(row=3,column=0,pady=12,sticky="w")
        ttk.Label(self.content_tab,text="Dica: depois de cadastrar o conteúdo, registre os resultados na aba Métricas.",
                  foreground="#b8c8d0").pack(anchor="w",pady=8)

    def _metrics_ui(self):
        ttk.Label(self.metrics_tab,text="Registrar resultados de um conteúdo",font=("Segoe UI",15,"bold")).pack(anchor="w",pady=(0,12))
        self.m_date=tk.StringVar(value=date.today().isoformat())
        self.m_account=tk.StringVar(value="Página")
        self.m_title=tk.StringVar()
        self.m_format=tk.StringVar(value="Reel")
        self.metric_vars={k:tk.StringVar(value="0") for k in ["views","reach","likes","comments","shares","follows","revenue"]}
        form=ttk.Frame(self.metrics_tab); form.pack(fill="x")
        self._field(form,"Data (AAAA-MM-DD)",self.m_date,0,0)
        self._combo(form,"Tipo de conta",self.m_account,["Página","Perfil profissional"],0,2)
        self._field(form,"Título do conteúdo",self.m_title,1,0,wide=True)
        self._combo(form,"Formato",self.m_format,["Reel","Vídeo","Imagem","Texto","Story"],2,0)
        names=[("Visualizações","views"),("Alcance","reach"),("Curtidas","likes"),("Comentários","comments"),
               ("Compartilhamentos","shares"),("Seguidores ganhos","follows"),("Receita (R$)","revenue")]
        for i,(label,key) in enumerate(names):
            self._field(form,label,self.metric_vars[key],3+i//3,(i%3)*2)
        ttk.Button(form,text="Salvar métricas",command=self.save_metric).grid(row=6,column=0,pady=12,sticky="w")
        row=ttk.Frame(self.metrics_tab); row.pack(fill="x",pady=(12,6))
        ttk.Button(row,text="Importar CSV",command=self.import_file).pack(side="left")
        ttk.Label(row,text="Importe relatórios exportados ou planilhas organizadas no modelo do README.",
                  foreground="#b8c8d0").pack(side="left",padx=12)
        self.metrics_tree=self._tree(self.metrics_tab,("date","account_type","title","views","reach","likes","comments","shares","follows","revenue"),
          ("Data","Conta","Conteúdo","Views","Alcance","Curtidas","Comentários","Compart.","Seguidores","R$"))
        self.metrics_tree.pack(fill="both",expand=True,pady=(8,0))

    def _analysis_ui(self):
        ttk.Label(self.analysis_tab,text="Diagnóstico e recomendações",font=("Segoe UI",15,"bold")).pack(anchor="w",pady=(0,10))
        ttk.Button(self.analysis_tab,text="Atualizar análise",command=self.refresh_analysis).pack(anchor="w",pady=(0,10))
        self.tips=tk.Text(self.analysis_tab,wrap="word",bg=PANEL,fg=TEXT,insertbackground=TEXT,
                          relief="flat",font=("Segoe UI",11),padx=14,pady=14)
        self.tips.pack(fill="both",expand=True)
        self.refresh_analysis()

    def _meta_ui(self):
        ttk.Label(self.meta_tab,text="Conexão oficial com a Meta",font=("Segoe UI",15,"bold")).pack(anchor="w",pady=(0,10))
        ttk.Label(self.meta_tab,text="A conexão inicial consulta dados básicos e tenta ler Insights de uma Página autorizada. O perfil profissional é acompanhado por importação/manual até confirmarmos suporte e permissões específicas.",
                  wraplength=900).pack(anchor="w",pady=(0,14))
        ttk.Button(self.meta_tab,text="Testar conexão da Página",command=self.test_meta).pack(anchor="w")
        self.meta_output=tk.Text(self.meta_tab,height=18,wrap="word",bg=PANEL,fg=TEXT,relief="flat",
                                 font=("Consolas",10),padx=12,pady=12)
        self.meta_output.pack(fill="both",expand=True,pady=12)
        ttk.Label(self.meta_tab,text="Configure o arquivo .env usando .env.example. Nunca cole seu token em conversas ou prints.",
                  foreground="#b8c8d0").pack(anchor="w")

    def _field(self,parent,label,var,row,col,wide=False):
        box=ttk.Frame(parent); box.grid(row=row,column=col,columnspan=2 if wide else 1,sticky="ew",padx=5,pady=5)
        ttk.Label(box,text=label).pack(anchor="w")
        ttk.Entry(box,textvariable=var,width=wide and 48 or 25).pack(fill="x",pady=(3,0))
        parent.columnconfigure(col,weight=1)
        if wide: parent.columnconfigure(col+1,weight=1)

    def _combo(self,parent,label,var,values,row,col):
        box=ttk.Frame(parent); box.grid(row=row,column=col,columnspan=2,sticky="ew",padx=5,pady=5)
        ttk.Label(box,text=label).pack(anchor="w")
        ttk.Combobox(box,textvariable=var,values=values,state="readonly").pack(fill="x",pady=(3,0))
        parent.columnconfigure(col,weight=1)

    def _tree(self,parent,keys,headers):
        tree=ttk.Treeview(parent,columns=keys,show="headings",height=10)
        for k,h in zip(keys,headers):
            tree.heading(k,text=h); tree.column(k,width=115,anchor="w")
        return tree

    def save_content(self):
        try:
            if not self.c_title.get().strip(): raise ValueError("Informe o título.")
            add_content(self.c_date.get(),self.c_account.get(),self.c_title.get().strip(),
                        self.c_format.get(),self.c_notes.get())
            messagebox.showinfo("FOX BOOST","Conteúdo cadastrado.")
            self.c_title.set(""); self.refresh()
        except Exception as e: messagebox.showerror("Erro",str(e))

    def save_metric(self):
        try:
            if not self.m_title.get().strip(): raise ValueError("Informe o título do conteúdo.")
            vals={k:(float(v.get().replace(",",".")) if k=="revenue" else int(v.get())) for k,v in self.metric_vars.items()}
            row=(None,self.m_date.get(),self.m_account.get(),self.m_title.get().strip(),self.m_format.get(),
                 vals["views"],vals["reach"],vals["likes"],vals["comments"],vals["shares"],vals["follows"],vals["revenue"],"manual")
            add_metric(row); messagebox.showinfo("FOX BOOST","Métricas salvas.")
            self.m_title.set("")
            for v in self.metric_vars.values(): v.set("0")
            self.refresh()
        except Exception as e: messagebox.showerror("Erro","Confira os campos numéricos e a data.\n"+str(e))

    def import_file(self):
        path=filedialog.askopenfilename(title="Selecionar relatório CSV",filetypes=[("CSV","*.csv"),("Todos","*.*")])
        if not path:return
        try:
            n=import_csv(path); self.refresh()
            messagebox.showinfo("Importação concluída",f"{n} registro(s) importado(s).")
        except Exception as e: messagebox.showerror("Falha na importação",str(e))

    def refresh(self):
        t=totals()
        self.kpis["views"].set(f'{t["views"]:,}'.replace(",","."))
        self.kpis["reach"].set(f'{t["reach"]:,}'.replace(",","."))
        self.kpis["posts"].set(str(t["posts"]))
        self.kpis["follows"].set(str(t["follows"]))
        self.kpis["revenue"].set(f'R$ {t["revenue"]:.2f}'.replace(".",","))
        interactions=t["likes"]+t["comments"]+t["shares"]
        rate=(interactions/t["reach"]*100) if t["reach"] else 0
        self.kpis["engagement"].set(f"{rate:.2f}%")
        for tree in [self.top_tree,self.metrics_tree]:
            for x in tree.get_children():tree.delete(x)
        for r in top_rows():
            self.top_tree.insert("", "end", values=(r["title"],r["account_type"],r["views"],r["reach"],r["shares"]))
        for r in all_metrics():
            self.metrics_tree.insert("", "end", values=(r["date"],r["account_type"],r["title"],r["views"],r["reach"],
                r["likes"],r["comments"],r["shares"],r["follows"],f'{r["revenue"]:.2f}'))
        self.refresh_analysis()

    def refresh_analysis(self):
        self.tips.delete("1.0","end")
        for i,tip in enumerate(recommendations(),1):
            self.tips.insert("end",f"{i}. {tip}\n\n")

    def test_meta(self):
        self.meta_output.delete("1.0","end")
        try:
            info=get_page_info()
            self.meta_output.insert("end","CONEXÃO BÁSICA OK\n\n")
            self.meta_output.insert("end",f"Nome: {info.get('name','Não informado')}\nID: {info.get('id','')}\n")
            if "followers_count" in info:self.meta_output.insert("end",f"Seguidores: {info['followers_count']}\n")
            self.meta_output.insert("end","\nTentando consultar Insights...\n")
            try:
                insights=get_page_insights()
                self.meta_output.insert("end",str(insights))
            except Exception as e:
                self.meta_output.insert("end",f"Insights não disponíveis nesta configuração:\n{e}\n\nA conexão básica funcionou; revise permissões e métricas liberadas para sua Página.")
        except Exception as e:
            self.meta_output.insert("end",f"Não foi possível conectar:\n{e}\n\nConfira o .env, token, ID da Página e permissões.")

def main():
    init_db()
    app=FoxApp()
    app.mainloop()

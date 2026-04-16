import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

sys.path.insert(0, str(Path(__file__).parent))

COR_BG     = "#f0f0f0"
COR_FRAME  = "#ffffff"
COR_BOTAO  = "#11b943"
COR_OK     = "#16a34a"
COR_ERRO   = "#dc2626"
COR_AVISO  = "#d97706"
FONTE      = ("Segoe UI", 10)
FONTE_T    = ("Segoe UI", 13, "bold")
FONTE_MONO = ("Courier New", 9)


class CorretorApp(tk.Tk):
    def __init__(self):

        super().__init__()
        self.title("Corretor de Listas C++ ")
        self.resizable(False, False)
        self.configure(bg=COR_BG)
        self.minsize(680, 560)

        self.var_api_key = tk.StringVar()
        self.var_pdf = tk.StringVar()
        self.var_gabarito = tk.StringVar()
        self.var_pasta = tk.StringVar()
        self.var_saida = tk.StringVar(value=str(Path(__file__).parent / "saida"))

        self._lista_cache: str | None = None
        self._rodando = False

        self._build_ui()

    def _build_ui(self):
        
        # Definindo a etiqueta do topo da janela
        tk.Label(self, text="Corretor Automatico de Listas C++",
                 font=FONTE_T, 
                 bg=COR_BG, 
                 pady=8).pack(fill="x", padx=16)


        cfg = tk.LabelFrame(self, 
                            font=FONTE,
                            bg=COR_FRAME, 
                            padx=10, 
                            pady=8)
        
        cfg.pack(fill="x", 
                 padx=16, 
                 pady=(0, 8))
        

        cfg.columnconfigure(1, weight=1)

        self._row_entry(cfg, 0, "Chave API Groq:", self.var_api_key, show="*")
        self._row_file(cfg, 1, "Lista (PDF):",    self.var_pdf,[("PDF","*.pdf")], extra=self._on_pdf)
        self._row_file(cfg, 2, "Gabarito (.cpp):", self.var_gabarito,[("C++","*.cpp")])
        self._row_dir(cfg, 3, "Pasta do aluno:",  self.var_pasta)
        self._row_dir(cfg, 4, "Pasta de saida:",  self.var_saida)

        # Botões
        bar = tk.Frame(self, 
                       bg=COR_BG)
        
        bar.pack(fill="x", padx=16, pady=4)

        self.btn = tk.Button(bar, 
                             text="Corrigir",
                             font=FONTE, 
                             bg=COR_BOTAO, 
                             fg="white",
                             activebackground="#1d4ed8", 
                             cursor="hand2",
                             relief="flat", 
                             padx=300, 
                             pady=6,
                             command=self._iniciar)
        
        self.btn.pack(side="bottom")

        self.lbl_status = tk.Label(bar, text="", font=FONTE, bg=COR_BG)
        self.lbl_status.pack(side="left", padx=8)

        log_frame = tk.LabelFrame(self, text="Diagnóstico",
                                  font=FONTE,
                                  bg=COR_FRAME, 
                                  padx=4, 
                                  pady=4)
        
        log_frame.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        self.log = scrolledtext.ScrolledText(log_frame, 
                                             font=FONTE_MONO, 
                                             state="disabled",
                                             bg="#5f5e5e", 
                                             fg="#d4d4d4", 
                                             relief="flat", 
                                             wrap="word")
        
        self.log.pack(fill="both", 
                      expand=True)
        
        self.log.tag_config("ok",    
                            foreground="#4ec9b0")
        
        self.log.tag_config("erro",  
                            foreground="#f44747")
        
        self.log.tag_config("aviso", 
                            foreground="#ce9178")
        
        self.log.tag_config("info",  
                            foreground="#9cdcfe")

        self.log.tag_config("titulo",
                            foreground="#dcdcaa",
                            font=FONTE_MONO + ("bold",))

    def _row_entry(self, p, row, label, var, show=None):

        tk.Label(p, text=label, 
                 font=FONTE, 
                 bg=COR_FRAME, anchor="w"
                 ).grid(row=row, column=0, sticky="w", pady=3, padx=(0,8))
        
        tk.Entry(p, textvariable=var,
                 font=FONTE,
                 show=show or "",
                 relief="solid", bd=1
                 ).grid(row=row, column=1, sticky="ew", pady=3)

    def _row_file(self, p, row, label, var, tipos, extra=None):
        tk.Label(p, text=label, 
                 font=FONTE, 
                 bg=COR_FRAME, 
                 anchor="w").grid(row=row, column=0, sticky="w", pady=3, padx=(0,8))
        
        f = tk.Frame(p, bg=COR_FRAME)
        f.grid(row=row, column=1, sticky="ew", pady=3)
        f.columnconfigure(0, weight=1)

        tk.Entry(f, textvariable=var, font=FONTE, relief="solid", bd=1).grid(row=0, column=0, sticky="ew")

        def _sel():
            path = filedialog.askopenfilename(
                filetypes=tipos + [("Todos","*.*")])
            if path:
                var.set(path)
                if extra: extra(path)

        tk.Button(f, text="...", 
                  font=FONTE, relief="flat",
                  bg="#e5e7eb", 
                  cursor="hand2", 
                  padx=6,
                  command=_sel).grid(row=0, column=1, padx=(4,0))

    def _row_dir(self, p, row, label, var, hint=""):
        tk.Label(p, text=label, 
                 font=FONTE,
                 bg=COR_FRAME, 
                 anchor="w").grid(row=row, column=0, sticky="w", pady=3, padx=(0,8))
        
        f = tk.Frame(p, bg=COR_FRAME)
        f.grid(row=row, column=1, sticky="ew", pady=3)
        f.columnconfigure(0, weight=1)

        tk.Entry(f, textvariable=var, font=FONTE, relief="solid", bd=1
                 ).grid(row=0, column=0, sticky="ew")
        
        if hint:
            tk.Label(f, text=hint, 
                     font=("Segoe UI", 8),
                     bg=COR_FRAME, 
                     fg="#6b7280"
                     ).grid(row=1, column=0, columnspan=2, sticky="w")
            
        def _sel():

            path = filedialog.askdirectory()
            if path: var.set(path)

        tk.Button(f, text="...", 
                  font=FONTE, 
                  relief="flat",
                  bg="#e5e7eb", 
                  cursor="hand2", 
                  padx=6,
                  command=_sel).grid(row=0, column=1, padx=(4,0))

    def _on_pdf(self, path: str):
        self._lista_cache = None
        self._log(f"Extraindo exercicios de: {Path(path).name}...", "info")

        try:
            from core.pdf_extractor import extrair_lista_do_pdf

            self._lista_cache = extrair_lista_do_pdf(path)
            n = self._lista_cache.count("QUESTAO ")
            self._log(f"  OK — {n} questao(es) encontrada(s).", "ok")

        except Exception as e:
            self._log(f"  ERRO: {e}", "erro")

    def _log(self, msg: str, tag: str = ""):
        def _ins():
            self.log.configure(state="normal")
            self.log.insert("end", msg + "\n", tag)
            self.log.see("end")
            self.log.configure(state="disabled")
        self.after(0, _ins)

    def _status(self, msg, cor="black"):
        self.after(0, lambda: self.lbl_status.config(text=msg, fg=cor))

    def _validar(self) -> bool:
        if not self.var_api_key.get().strip():
            return False
        
        if not self._lista_cache:
            return False
        
        if not self.var_gabarito.get():
            return False
        
        pasta = self.var_pasta.get()

        if not pasta or not Path(pasta).is_dir():
            return False
        
        cpps = list(Path(pasta).glob("*.cpp"))

        if not cpps:
            return False
        
        return True

    def _iniciar(self):
        if self._rodando or not self._validar():
            return
        
        self._rodando = True
        self.btn.config(state="disabled")
        self._status("Corrigindo...", COR_AVISO)
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        from pipeline import corrigir_aluno

        pasta_aluno = Path(self.var_pasta.get())
        pasta_saida = Path(self.var_saida.get())
        pasta_saida.mkdir(parents=True, exist_ok=True)
        nome = pasta_aluno.name

        self._log(f"\n{'='*50}", "titulo")
        self._log(f"  Aluno: {nome}", "titulo")
        self._log(f"{'='*50}", "titulo")

        try:
            res = corrigir_aluno(
                lista_txt = self._lista_cache,
                gabarito_cpp = Path(self.var_gabarito.get()).read_text(encoding="utf-8"),
                pasta_aluno = pasta_aluno,
                nome_aluno = nome,
                caminho_saida= str(pasta_saida / f"relatorio_{nome}.txt"),
                api_key = self.var_api_key.get().strip(),
                log = self._log,
            )
            tag = "ok" if res["nota_final"] >= 70 else ("aviso" if res["nota_final"] >= 50 else "erro")

            self._log(f"\n  NOTA FINAL: {res['nota_final']}/100", tag)
            self._status(f"Concluido! Nota: {res['nota_final']}/100", COR_OK)

        except Exception as e:
            self._log(f"\n  ERRO: {e}", "erro")
            self._status("Erro durante a correcao.", COR_ERRO)

        self._rodando = False
        self.after(0, lambda: self.btn.config(state="normal"))

if __name__ == "__main__":
    CorretorApp().mainloop()

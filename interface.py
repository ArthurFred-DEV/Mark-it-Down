"""Portuguese Tkinter interface for the local Markdown converter."""

from queue import Empty, Queue
import sys
from threading import Thread
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class ConversorApp:
    def __init__(self, root, converter):
        self.root = root
        self.converter = converter
        self.resultados = Queue()
        self.convertendo = False

        root.title("Conversor MarkItDown")
        root.minsize(560, 285)
        root.protocol("WM_DELETE_WINDOW", self.fechar)
        self.arquivo_entrada = tk.StringVar(root)
        self.pasta_saida = tk.StringVar(root)
        self.status = tk.StringVar(root, "Selecione um arquivo para começar.")
        self.montar_interface()

    def montar_interface(self):
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)

        ttk.Label(
            frame,
            text="Conversor de arquivos para Markdown",
            font=("Segoe UI", 14, "bold"),
        ).grid(row=0, column=0, columnspan=3, pady=(0, 16), sticky="w")

        ttk.Label(frame, text="Arquivo:").grid(row=1, column=0, sticky="w", pady=5)
        self.entrada = ttk.Entry(frame, textvariable=self.arquivo_entrada, width=42)
        self.entrada.grid(row=1, column=1, padx=8, pady=5, sticky="ew")
        self.btn_arquivo = ttk.Button(frame, text="Selecionar...", command=self.selecionar_arquivo)
        self.btn_arquivo.grid(row=1, column=2, pady=5, sticky="ew")

        ttk.Label(frame, text="Salvar em:").grid(row=2, column=0, sticky="w", pady=5)
        self.destino = ttk.Entry(frame, textvariable=self.pasta_saida, width=42)
        self.destino.grid(row=2, column=1, padx=8, pady=5, sticky="ew")
        self.btn_pasta = ttk.Button(frame, text="Selecionar...", command=self.selecionar_pasta)
        self.btn_pasta.grid(row=2, column=2, pady=5, sticky="ew")

        self.btn_converter = ttk.Button(frame, text="Converter", command=self.iniciar_conversao)
        self.btn_converter.grid(row=3, column=0, columnspan=3, pady=(16, 8))

        self.progresso = ttk.Progressbar(frame, mode="indeterminate")
        self.progresso.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(0, 8))

        ttk.Label(
            frame, textvariable=self.status, wraplength=500, justify="left"
        ).grid(row=5, column=0, columnspan=3, sticky="w")
        self.controles = (
            self.entrada, self.destino, self.btn_arquivo, self.btn_pasta, self.btn_converter
        )

    def selecionar_arquivo(self):
        caminho = filedialog.askopenfilename(
            parent=self.root,
            title="Selecione o arquivo para converter",
            filetypes=[
                (
                    "Documentos",
                    "*.pdf *.docx *.pptx *.xlsx *.xls *.html *.htm *.csv *.json *.xml *.txt",
                ),
                ("Todos os arquivos", "*"),
            ],
        )
        if caminho:
            self.arquivo_entrada.set(caminho)

    def selecionar_pasta(self):
        caminho = filedialog.askdirectory(parent=self.root, title="Selecione a pasta de destino")
        if caminho:
            self.pasta_saida.set(caminho)

    def iniciar_conversao(self):
        if self.convertendo:
            return

        arquivo = self.arquivo_entrada.get().strip()
        if not arquivo:
            messagebox.showwarning("Atenção", "Selecione um arquivo para converter.", parent=self.root)
            return
        pasta = self.pasta_saida.get().strip() or None

        self.convertendo = True
        for controle in self.controles:
            controle.state(["disabled"])
        self.status.set("Convertendo...")
        self.progresso.start()
        Thread(target=self.converter_em_segundo_plano, args=(arquivo, pasta), daemon=True).start()
        self.root.after(80, self.verificar_resultado)

    def converter_em_segundo_plano(self, arquivo, pasta):
        # The worker only performs I/O. All Tkinter calls stay on the UI thread.
        try:
            self.resultados.put((True, self.converter(arquivo, pasta)))
        except Exception as erro:
            self.resultados.put((False, str(erro)))

    def verificar_resultado(self):
        try:
            sucesso, mensagem = self.resultados.get_nowait()
        except Empty:
            self.root.after(80, self.verificar_resultado)
            return

        self.convertendo = False
        self.progresso.stop()
        for controle in self.controles:
            controle.state(["!disabled"])

        if sucesso:
            self.status.set(f"Salvo em: {mensagem}")
            messagebox.showinfo(
                "Conversão concluída", f"Arquivo salvo em:\n{mensagem}", parent=self.root
            )
        else:
            self.status.set("Erro na conversão.")
            messagebox.showerror("Falha na conversão", mensagem, parent=self.root)

    def fechar(self):
        if self.convertendo:
            self.status.set("Aguarde a conversão terminar para fechar.")
        else:
            self.root.destroy()


def iniciar_interface(converter) -> int:
    try:
        root = tk.Tk()
    except tk.TclError as erro:
        print(
            f"Não foi possível abrir a interface: {erro}. "
            "Passe o arquivo como argumento para usar o terminal.",
            file=sys.stderr,
        )
        return 1

    ConversorApp(root, converter)
    root.mainloop()
    return 0

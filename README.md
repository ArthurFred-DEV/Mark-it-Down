# Mark it Down

**Python · Tkinter · MarkItDown**

Aplicativo de desktop para transformar documentos em arquivos Markdown. Selecione um arquivo, escolha a pasta de destino e acompanhe a conversão pela janela do aplicativo.

Por exemplo, ao selecionar `relatorio.docx` e escolher a pasta `notas`, o aplicativo grava o texto convertido em `notas/relatorio.md` com codificação UTF-8.

## Instalação e execução

Use Python com Tkinter disponível. Para verificar a interface gráfica, execute `python -m tkinter` e feche a janela de teste.

```bash
git clone https://github.com/ArthurFred-DEV/Mark-it-Down.git
cd Mark-it-Down
python -m pip install "markitdown[all]"
python conversor_markitdown.py
```

## Converter um documento

1. Em **Arquivo**, clique em **Selecionar...** e escolha um documento, como PDF, DOCX, PPTX ou XLSX.
2. Confira **Salvar em**. Quando o campo está vazio, o aplicativo sugere a pasta do arquivo original.
3. Clique em **Converter**. Ao concluir, a janela mostra o caminho do arquivo gerado.

> **Atenção** — se já existir um arquivo `.md` com o mesmo nome na pasta de destino, ele será sobrescrito sem confirmação.

## Como a interface permanece responsiva

A classe [ConversorApp](./conversor_markitdown.py) coordena a janela e a conversão. A biblioteca [MarkItDown da Microsoft](https://github.com/microsoft/markitdown) faz a extração do conteúdo.

- **Validação** — antes de começar, o aplicativo verifica se o arquivo e a pasta existem.
- **Processamento** — uma thread separada executa a conversão enquanto o botão fica desativado para evitar cliques duplicados.
- **Resultado** — `root.after()` agenda a atualização da interface na thread principal. A janela exibe o caminho de saída ou os detalhes do erro e libera o botão para a próxima conversão.

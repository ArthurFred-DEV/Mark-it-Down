# Mark-it-Down

A Python desktop app for turning local documents into Markdown. Pick a file, choose where to save it, and extract text you can edit, search, or reuse in your notes. The interface is in Brazilian Portuguese.

**Em português:** conversor de documentos locais para Markdown, com interface em português e opção de usar pelo terminal.

## What it does

- Converts one file at a time using Microsoft's [MarkItDown](https://github.com/microsoft/markitdown) library.
- Accepts common documents such as PDF (with selectable text), DOCX, PPTX, XLS/XLSX, HTML, CSV, JSON, XML, and plain text.
- Writes UTF-8 Markdown without changing the source file. If `notes.md` already exists, the next conversion saves as `notes (2).md`.
- Runs the conversion in a background thread so the Tkinter window stays responsive. A terminal mode uses the same conversion logic.

## Run locally

You need Python 3.10–3.14. For the graphical app, check Tkinter with `python -m tkinter`. If that fails on Debian or Ubuntu, install the `python3-tk` package for your Python installation, or use terminal mode without Tkinter.

Clone the repository:

```bash
git clone https://github.com/ArthurFred-DEV/Mark-it-Down.git
cd Mark-it-Down
```

**Windows (PowerShell)**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe conversor_markitdown.py
```

**macOS / Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python conversor_markitdown.py
```

Choose a file, optionally choose an output folder, then click **Converter**. Leaving **Salvar em** blank saves next to the source.

## Try it from the terminal

Use the same virtual-environment interpreter from the setup commands above in place of `python` if you have not activated it. This example uses the included [HTML fixture](examples/meeting-notes.html) and saves its Markdown in the current folder:

```bash
python conversor_markitdown.py examples/meeting-notes.html --output-dir .
```

The output is `meeting-notes.md`. Open it to see the heading, paragraph, and list extracted from the HTML. Pass `--help` for the available arguments.

## What to expect from the output

Markdown captures content and basic structure, not the exact page layout. Scanned PDFs may produce little or no text because this app does not configure OCR. The app passes local paths to MarkItDown and does not configure a cloud client, transcription, or third-party plugins. Use it with files you trust.

## Project structure and tests

- `conversor_markitdown.py`: local conversion, UTF-8 output, and terminal entry point.
- `interface.py`: Tkinter UI; a queue hands worker results back to the UI thread.
- `tests/`: terminal and file-handling tests, including filename collisions and failures.

After installing the dependencies, run:

```bash
python -m unittest discover -s tests -v
```

Conversion engine: [Microsoft MarkItDown](https://github.com/microsoft/markitdown). This repository is a separate desktop wrapper, not the upstream library.

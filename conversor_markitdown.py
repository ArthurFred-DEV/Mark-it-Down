"""Convert local documents to Markdown from the desktop or terminal."""

import argparse
from itertools import count
from pathlib import Path
import sys


def salvar_markdown(pasta: Path, nome: str, texto: str) -> Path:
    """Write UTF-8 Markdown without replacing files already in the destination."""
    for numero in count(1):
        sufixo = "" if numero == 1 else f" ({numero})"
        caminho = pasta / f"{nome}{sufixo}.md"
        try:
            arquivo = caminho.open("x", encoding="utf-8", newline="\n")
        except FileExistsError:
            continue
        try:
            with arquivo:
                arquivo.write(texto)
        except Exception:
            # A failed write should not leave an incomplete conversion behind.
            try:
                caminho.unlink()
            except OSError:
                pass
            raise
        return caminho


def converter_arquivo(entrada: str | Path, saida: str | Path | None = None) -> Path:
    arquivo = Path(entrada).expanduser().absolute()
    if not arquivo.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {arquivo}")

    pasta = Path(saida).expanduser().absolute() if saida is not None else arquivo.parent
    if not pasta.is_dir():
        raise NotADirectoryError(f"Pasta de destino não encontrada: {pasta}")

    try:
        from markitdown import MarkItDown
    except ModuleNotFoundError as erro:
        if erro.name != "markitdown":
            raise
        raise RuntimeError(
            "Instale a dependência com: python -m pip install -r requirements.txt"
        ) from erro

    conversor = MarkItDown(enable_plugins=False)
    resultado = conversor.convert_local(str(arquivo))
    return salvar_markdown(pasta, arquivo.stem, resultado.markdown)


def main(argumentos: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Converta um arquivo local para Markdown. Sem argumentos, abre a interface."
    )
    parser.add_argument("arquivo", nargs="?", help="caminho do arquivo de entrada")
    parser.add_argument("-o", "--output-dir", help="pasta de destino (padrão: pasta do arquivo)")
    args = parser.parse_args(argumentos)

    if args.arquivo is None:
        if args.output_dir is not None:
            parser.error("--output-dir precisa de um arquivo de entrada")
        try:
            from interface import iniciar_interface
        except ModuleNotFoundError as erro:
            if erro.name not in {"tkinter", "_tkinter"}:
                raise
            print(
                "Tkinter não está instalado. Use um arquivo como argumento para converter pelo terminal.",
                file=sys.stderr,
            )
            return 1
        return iniciar_interface(converter_arquivo)

    try:
        caminho = converter_arquivo(args.arquivo, args.output_dir)
    except Exception as erro:
        print(f"Falha na conversão: {erro}", file=sys.stderr)
        return 1

    print(caminho)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

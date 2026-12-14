from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from conversor_markitdown import converter_arquivo, salvar_markdown


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "conversor_markitdown.py"


class ConversorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pasta = Path(self.tmp.name)

    def executar_cli(self, *argumentos):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, argumentos)],
            capture_output=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            check=False,
        )

    def test_cli_converte_html_para_markdown_utf8(self):
        arquivo = self.pasta / "Reunião de terça.html"
        arquivo.write_text(
            '<meta charset="utf-8"><h1>Reunião</h1><p>Decisão da equipe.</p>',
            encoding="utf-8",
        )
        destino = self.pasta / "resultado"
        destino.mkdir()

        resultado = self.executar_cli(arquivo, "--output-dir", destino)

        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        saida = destino / "Reunião de terça.md"
        self.assertEqual(Path(resultado.stdout.strip()), saida)
        markdown = saida.read_text(encoding="utf-8")
        self.assertIn("Reunião", markdown)
        self.assertIn("Decisão da equipe.", markdown)
        self.assertNotIn("<h1>", markdown)

    def test_terminal_usa_pasta_do_arquivo_se_nao_ha_destino(self):
        arquivo = self.pasta / "notas.txt"
        arquivo.write_text("Uma nota simples.", encoding="utf-8")
        resultado = self.executar_cli(arquivo)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(
            (self.pasta / "notas.md").read_text(encoding="utf-8").strip(),
            "Uma nota simples.",
        )

    def test_mesmo_nome_nao_sobrescreve(self):
        primeira = salvar_markdown(self.pasta, "notas", "Original")
        segunda = salvar_markdown(self.pasta, "notas", "Atualização")
        self.assertEqual(primeira.read_text(encoding="utf-8"), "Original")
        self.assertEqual(segunda.name, "notas (2).md")
        self.assertEqual(segunda.read_text(encoding="utf-8"), "Atualização")

    def test_gravacoes_concorrentes_nao_sobrescrevem(self):
        with ThreadPoolExecutor(max_workers=2) as threads:
            a = threads.submit(salvar_markdown, self.pasta, "notas", "A")
            b = threads.submit(salvar_markdown, self.pasta, "notas", "B")
            caminhos = {a.result(), b.result()}
        self.assertEqual({p.name for p in caminhos}, {"notas.md", "notas (2).md"})
        self.assertEqual({p.read_text(encoding="utf-8") for p in caminhos}, {"A", "B"})

    def test_erro_de_escrita_remove_arquivo_incompleto(self):
        with self.assertRaises(UnicodeEncodeError):
            salvar_markdown(self.pasta, "notas", "\ud800")
        self.assertEqual(list(self.pasta.iterdir()), [])

    def test_entrada_inexistente_retorna_erro_no_terminal(self):
        resultado = self.executar_cli(self.pasta / "inexistente.pdf")
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("Arquivo não encontrado", resultado.stderr)
        self.assertEqual(list(self.pasta.iterdir()), [])

    def test_pasta_inexistente_nao_cria_saida(self):
        arquivo = self.pasta / "notas.txt"
        arquivo.write_text("A", encoding="utf-8")
        with self.assertRaises(NotADirectoryError):
            converter_arquivo(arquivo, self.pasta / "ausente")
        self.assertEqual(list(self.pasta.iterdir()), [arquivo])

    def test_falha_do_conversor_nao_cria_saida(self):
        arquivo = self.pasta / "notas.txt"
        arquivo.write_text("A", encoding="utf-8")
        with patch("markitdown.MarkItDown") as motor:
            motor.return_value.convert_local.side_effect = ValueError("Falha simulada.")
            with self.assertRaisesRegex(ValueError, "Falha simulada"):
                converter_arquivo(arquivo)
        self.assertEqual(list(self.pasta.iterdir()), [arquivo])


if __name__ == "__main__":
    unittest.main()

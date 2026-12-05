"""Testes da leitura das entradas."""

import os
import tempfile
import unittest

from src.leitura import ErroEntrada, ler_arquivos, ler_processos, ler_strings


class TestLeitura(unittest.TestCase):

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)

    def _arquivo(self, conteudo):
        caminho = os.path.join(self.pasta.name, "entrada.txt")
        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(conteudo)
        return caminho

    def test_pid_segue_a_ordem_das_linhas(self):
        processos = ler_processos(self._arquivo(
            "2, 0, 3, 4, 0, 0, 0, 0\n\n8, 1, 2, 8, 2, 1, 1, 2\n"))
        self.assertEqual([p.pid for p in processos], [0, 1])
        segundo = processos[1]
        self.assertEqual(
            (segundo.tempo_inicializacao, segundo.max_frames,
             segundo.impressoras, segundo.discos_sata), (8, 8, 2, 2))

    def test_le_segmentos_e_operacoes(self):
        total, segmentos, operacoes = ler_arquivos(self._arquivo(
            "10\n1\nX, 0, 2\n0, 0, A, 5\n0, 1, X\n"))
        self.assertEqual((total, segmentos), (10, [("X", 0, 2)]))
        self.assertEqual((operacoes[0].nome, operacoes[0].blocos), ("A", 5))
        self.assertEqual((operacoes[1].codigo, operacoes[1].nome), (1, "X"))

    def test_le_strings_de_referencia(self):
        self.assertEqual(ler_strings(self._arquivo("1,2,3\n4, 5\n")),
                         [[1, 2, 3], [4, 5]])

    def test_arquivo_inexistente(self):
        with self.assertRaises(ErroEntrada):
            ler_processos(os.path.join(self.pasta.name, "nao_existe.txt"))

    def test_linhas_mal_formadas(self):
        casos = ((ler_processos, "1, 2, 3\n"),
                 (ler_processos, "0, 0, 0, 4, 0, 0, 0, 0\n"),
                 (ler_strings, "1,a,3\n"),
                 (ler_arquivos, "10\n"),
                 (ler_arquivos, "10\n2\nX, 0, 2\n"),
                 (ler_arquivos, "10\n0\n0, 0, A\n"),
                 (ler_arquivos, "10\n0\n0, 7, A\n"))
        for leitor, conteudo in casos:
            with self.subTest(conteudo=conteudo):
                with self.assertRaises(ErroEntrada):
                    leitor(self._arquivo(conteudo))


if __name__ == "__main__":
    unittest.main()

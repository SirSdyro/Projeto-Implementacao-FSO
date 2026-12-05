"""Testes do dispatcher."""

import io
import re
import unittest
from contextlib import redirect_stdout

from dispatcher import Despachante, simular
from src.processo import Processo


def criar(pid, chegada=0, prioridade=1, tempo=2, frames=1, **recursos):
    return Processo(pid, chegada, prioridade, tempo, frames, **recursos)


def rodar(*processos):
    """Devolve a saida impressa e o despachante, ja executado."""
    despachante = Despachante(list(processos), [[1]] * len(processos))
    saida = io.StringIO()
    with redirect_stdout(saida):
        despachante.executar()
    return saida.getvalue(), despachante


def ordem_de_execucao(saida):
    """PIDs na ordem em que cada instrucao rodou."""
    return [int(pid) for pid in re.findall(r"P(\d+) instruction", saida)]


class TestDespachante(unittest.TestCase):

    def test_usuarios_alternam_a_cada_quantum(self):
        saida, _ = rodar(criar(0), criar(1))
        self.assertEqual(ordem_de_execucao(saida), [0, 1, 0, 1])

    def test_tempo_real_nao_e_preemptado(self):
        saida, _ = rodar(criar(0, prioridade=0, tempo=3),
                         criar(1, chegada=1, prioridade=0))
        self.assertEqual(ordem_de_execucao(saida), [0, 0, 0, 1, 1])

    def test_tempo_real_passa_na_frente_de_usuario(self):
        saida, _ = rodar(criar(0, tempo=3), criar(1, chegada=1, prioridade=0))
        self.assertEqual(ordem_de_execucao(saida), [0, 1, 1, 0, 0])

    def test_espera_o_recurso_ser_liberado(self):
        saida, _ = rodar(criar(0, modems=1), criar(1, modems=1))
        self.assertEqual(ordem_de_execucao(saida), [0, 0, 1, 1])

    def test_espera_a_memoria_ser_liberada(self):
        saida, _ = rodar(criar(0, frames=12), criar(1, frames=1))
        self.assertEqual(ordem_de_execucao(saida), [0, 0, 1, 1])

    def test_relogio_avanca_com_a_cpu_ociosa(self):
        saida, _ = rodar(criar(0, chegada=5))
        self.assertEqual(ordem_de_execucao(saida), [0, 0])

    def test_pedidos_impossiveis_sao_rejeitados(self):
        saida, despachante = rodar(criar(0, frames=13),
                                   criar(1, prioridade=0, impressoras=1),
                                   criar(2))
        self.assertIn("O processo 0 foi rejeitado", saida)
        self.assertIn("O processo 1 foi rejeitado", saida)
        self.assertEqual(list(despachante.faltas_de_pagina()), [2])

    def test_dispatcher_aparece_uma_vez_por_processo(self):
        saida, _ = rodar(criar(0, tempo=3), criar(1, tempo=3))
        self.assertEqual(saida.count("dispatcher =>"), 2)

    def test_faltam_strings_de_referencia(self):
        with self.assertRaises(Exception):
            Despachante([criar(0)], [])


class TestExemploDaEspecificacao(unittest.TestCase):

    def test_faltas_operacoes_e_mapa(self):
        saida = io.StringIO()
        with redirect_stdout(saida):
            simular("exemplos/processes.txt", "exemplos/files.txt",
                    "exemplos/string.txt")
        texto = saida.getvalue()
        self.assertIn("P0 = 7 faltas de páginas", texto)
        self.assertIn("P1 = 15 faltas de páginas", texto)
        self.assertIn("O processo 0 criou o arquivo D (blocos 0, 1 e 2).", texto)
        self.assertIn("D D D Y 0 Z Z Z E E", texto)


if __name__ == "__main__":
    unittest.main()

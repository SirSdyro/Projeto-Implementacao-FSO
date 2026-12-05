"""Testes do gerenciador de filas."""

import unittest

from src.filas import LIMITE_ENVELHECIMENTO, MAX_PROCESSOS, GerenciadorFilas
from src.processo import Processo


def criar(pid, prioridade=1, tempo=3):
    """Processo com valores padrao para os campos que o teste nao usa."""
    return Processo(pid=pid, tempo_inicializacao=0, prioridade=prioridade,
                    tempo_processador=tempo, max_frames=1)


class TestGerenciadorFilas(unittest.TestCase):

    def setUp(self):
        self.filas = GerenciadorFilas()

    def _admitir(self, *processos):
        for processo in processos:
            self.assertTrue(self.filas.entrar_na_fila_global(processo))
            self.filas.admitir(processo)

    def test_tempo_real_sai_na_ordem_de_chegada(self):
        primeiro, segundo = criar(0, 0), criar(1, 0)
        self._admitir(primeiro, segundo)
        self.assertIs(self.filas.proximo(), primeiro)
        self.assertIs(self.filas.proximo(), segundo)

    def test_tempo_real_sai_antes_de_usuario(self):
        usuario, tempo_real = criar(0, 1), criar(1, 0)
        self._admitir(usuario, tempo_real)
        self.assertIs(self.filas.proximo(), tempo_real)
        self.assertIs(self.filas.proximo(), usuario)

    def test_fila_de_usuario_de_menor_numero_sai_primeiro(self):
        baixa, alta = criar(0, 3), criar(1, 1)
        self._admitir(baixa, alta)
        self.assertIs(self.filas.proximo(), alta)

    def test_quem_gasta_o_quantum_desce_ate_a_fila_3(self):
        processo = criar(0, 1)
        self._admitir(processo)
        for esperada in (2, 3, 3):
            self.assertIs(self.filas.proximo(), processo)
            self.filas.devolver(processo)
            self.assertEqual(processo.prioridade, esperada)

    def test_tempo_real_devolvido_volta_para_o_inicio(self):
        primeiro, segundo = criar(0, 0), criar(1, 0)
        self._admitir(primeiro, segundo)
        self.filas.devolver(self.filas.proximo())
        self.assertIs(self.filas.proximo(), primeiro)

    def test_processo_na_fila_3_sobe_depois_do_limite(self):
        processo = criar(0, 3)
        self._admitir(processo)
        for _ in range(LIMITE_ENVELHECIMENTO - 1):
            self.filas.envelhecer()
        self.assertEqual(processo.prioridade, 3)
        self.filas.envelhecer()
        self.assertEqual(processo.prioridade, 2)
        self.assertEqual(processo.tempo_em_espera, 0)

    def test_envelhecimento_nao_passa_da_fila_1(self):
        processo = criar(0, 1)
        self._admitir(processo)
        for _ in range(LIMITE_ENVELHECIMENTO * 3):
            self.filas.envelhecer()
        self.assertEqual(processo.prioridade, 1)

    def test_processo_1001_e_recusado(self):
        for pid in range(MAX_PROCESSOS):
            self.assertTrue(self.filas.entrar_na_fila_global(criar(pid)))
        self.assertFalse(self.filas.entrar_na_fila_global(criar(MAX_PROCESSOS)))

    def test_fila_global_mantem_a_ordem_e_admitir_remove(self):
        a, b = criar(0), criar(1)
        self.filas.entrar_na_fila_global(a)
        self.filas.entrar_na_fila_global(b)
        self.assertEqual(self.filas.proximos_da_fila_global(), [a, b])
        self.filas.admitir(a)
        self.assertEqual(self.filas.proximos_da_fila_global(), [b])
        self.assertTrue(self.filas.tem_pronto())

    def test_vazio_considera_a_fila_global(self):
        self.assertTrue(self.filas.vazio())
        processo = criar(0)
        self.filas.entrar_na_fila_global(processo)
        self.assertFalse(self.filas.vazio())
        self.assertFalse(self.filas.tem_pronto())
        self.filas.remover_da_fila_global(processo)
        self.assertTrue(self.filas.vazio())
        self.assertIsNone(self.filas.proximo())


if __name__ == "__main__":
    unittest.main()

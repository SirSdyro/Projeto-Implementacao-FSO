"""Testes da classe Processo."""

import unittest

from src.processo import Processo


def criar(pid=0, prioridade=1, tempo=3):
    """Processo com valores padrao para os campos que o teste nao usa."""
    return Processo(pid=pid, tempo_inicializacao=0, prioridade=prioridade,
                    tempo_processador=tempo, max_frames=1)


class TestProcesso(unittest.TestCase):

    def test_prioridade_zero_e_tempo_real(self):
        self.assertTrue(criar(prioridade=0).eh_tempo_real())
        self.assertFalse(criar(prioridade=1).eh_tempo_real())

    def test_tempo_restante_comeca_no_tempo_de_processador(self):
        self.assertEqual(criar(tempo=4).tempo_restante, 4)

    def test_instrucoes_sao_numeradas_a_partir_de_1(self):
        processo = criar(tempo=3)
        self.assertFalse(processo.ja_iniciou())
        numeros = [processo.executar_instrucao() for _ in range(3)]
        self.assertEqual(numeros, [1, 2, 3])
        self.assertTrue(processo.ja_iniciou())
        self.assertTrue(processo.terminou())

    def test_executar_depois_de_terminar_e_erro(self):
        processo = criar(tempo=1)
        processo.executar_instrucao()
        with self.assertRaises(RuntimeError):
            processo.executar_instrucao()

    def test_prioridade_de_usuario_acima_de_3_vai_para_a_fila_3(self):
        processo = criar(prioridade=7)
        self.assertEqual(processo.prioridade, 3)
        self.assertEqual(processo.prioridade_original, 7)
        self.assertFalse(processo.eh_tempo_real())


if __name__ == "__main__":
    unittest.main()

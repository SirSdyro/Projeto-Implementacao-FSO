"""Testes do gerenciador de memoria."""

import unittest
from dataclasses import dataclass

from src.memoria import GerenciadorMemoria


@dataclass
class ProcessoFalso:
    """Substituto de Processo, so com o que memoria.py usa."""

    pid: int
    max_frames: int
    prioridade: int = 1

    def eh_tempo_real(self) -> bool:
        return self.prioridade == 0


STRING_P0 = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
STRING_P1 = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 1, 0, 2, 8, 9, 10, 11, 12,
             9, 7, 8, 3, 0, 1, 15]


class TestGerenciadorMemoria(unittest.TestCase):

    def setUp(self):
        self.memoria = GerenciadorMemoria()

    def _rodar(self, processo, referencias):
        self.assertTrue(self.memoria.alocar(processo))
        return self.memoria.executar_string(processo.pid, referencias)

    def test_exemplo_processo_0_tem_7_faltas(self):
        self.assertEqual(self._rodar(ProcessoFalso(0, 4, 0), STRING_P0), 7)

    def test_exemplo_processo_1_tem_15_faltas(self):
        self.assertEqual(self._rodar(ProcessoFalso(1, 8, 0), STRING_P1), 15)

    def test_sem_pre_carga_seriam_8_e_16(self):
        for pid, frames, string, esperado in ((0, 4, STRING_P0, 8),
                                              (1, 8, STRING_P1, 16)):
            memoria = GerenciadorMemoria()
            self.assertTrue(memoria.alocar(ProcessoFalso(pid, frames, 0)))
            faltas = sum(memoria.referenciar(pid, p) for p in string)
            self.assertEqual(faltas, esperado)

    def test_pedido_maior_que_a_particao_e_rejeitado(self):
        self.assertFalse(self.memoria.cabe_no_sistema(ProcessoFalso(0, 9, 0)))
        self.assertFalse(self.memoria.cabe_no_sistema(ProcessoFalso(1, 13, 1)))
        self.assertTrue(self.memoria.cabe_no_sistema(ProcessoFalso(2, 8, 0)))
        self.assertTrue(self.memoria.cabe_no_sistema(ProcessoFalso(3, 12, 2)))

    def test_tempo_real_nao_usa_frames_de_usuario(self):
        self.assertTrue(self.memoria.alocar(ProcessoFalso(0, 8, 0)))
        self.assertFalse(self.memoria.pode_alocar(ProcessoFalso(1, 1, 0)))
        self.assertTrue(self.memoria.alocar(ProcessoFalso(2, 12, 3)))

    def test_liberar_devolve_os_frames(self):
        primeiro = ProcessoFalso(0, 12, 1)
        segundo = ProcessoFalso(1, 5, 1)
        self.memoria.alocar(primeiro)
        self.assertFalse(self.memoria.pode_alocar(segundo))
        self.memoria.liberar(primeiro)
        self.assertTrue(self.memoria.alocar(segundo))

    def test_faltas_continuam_depois_de_liberar(self):
        processo = ProcessoFalso(0, 4, 0)
        self._rodar(processo, STRING_P0)
        self.memoria.liberar(processo)
        self.assertEqual(self.memoria.faltas(0), 7)

    def test_lru_local_nao_toca_frames_de_outro_processo(self):
        a, b = ProcessoFalso(0, 2, 1), ProcessoFalso(1, 3, 1)
        self._rodar(a, [1, 2, 3, 4])
        self._rodar(b, [9, 8, 7, 6, 5])
        self.assertEqual(self.memoria.frames_de(0), [8, 9])
        self.assertEqual(self.memoria.frames_de(1), [10, 11, 12])
        self.assertFalse(self.memoria.referenciar(0, 4))
        self.assertTrue(self.memoria.referenciar(0, 1))

    def test_alocar_o_mesmo_processo_duas_vezes_e_recusado(self):
        processo = ProcessoFalso(0, 2, 1)
        self.assertTrue(self.memoria.alocar(processo))
        self.assertFalse(self.memoria.alocar(processo))


if __name__ == "__main__":
    unittest.main()

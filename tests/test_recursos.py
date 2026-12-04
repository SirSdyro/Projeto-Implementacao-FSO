"""Testes do gerenciador de recursos de E/S."""

import unittest
from dataclasses import dataclass

from src.recursos import GerenciadorRecursos


@dataclass
class ProcessoFalso:
    """Substituto de Processo, so com o que recursos.py usa."""

    pid: int
    prioridade: int = 1
    impressoras: int = 0
    scanners: int = 0
    modems: int = 0
    discos_sata: int = 0

    def eh_tempo_real(self) -> bool:
        return self.prioridade == 0


class TestGerenciadorRecursos(unittest.TestCase):

    def setUp(self):
        self.recursos = GerenciadorRecursos()

    def test_terceira_impressora_fica_esperando(self):
        self.assertTrue(self.recursos.alocar(ProcessoFalso(0, impressoras=2)))
        self.assertFalse(self.recursos.alocar(ProcessoFalso(1, impressoras=1)))

    def test_alocacao_tudo_ou_nada(self):
        self.recursos.alocar(ProcessoFalso(0, modems=1))
        self.assertFalse(
            self.recursos.alocar(ProcessoFalso(1, scanners=1, modems=1)))
        self.assertTrue(self.recursos.alocar(ProcessoFalso(2, scanners=1)))

    def test_liberar_permite_nova_alocacao(self):
        primeiro = ProcessoFalso(0, discos_sata=2)
        segundo = ProcessoFalso(1, discos_sata=2)
        self.recursos.alocar(primeiro)
        self.assertFalse(self.recursos.pode_alocar(segundo))
        self.recursos.liberar(primeiro)
        self.assertTrue(self.recursos.alocar(segundo))

    def test_liberar_duas_vezes_nao_cria_dispositivos(self):
        processo = ProcessoFalso(0, scanners=1)
        self.recursos.alocar(processo)
        self.recursos.liberar(processo)
        self.recursos.liberar(processo)
        self.assertTrue(self.recursos.alocar(ProcessoFalso(1, scanners=1)))
        self.assertFalse(self.recursos.alocar(ProcessoFalso(2, scanners=1)))

    def test_alocar_o_mesmo_processo_duas_vezes_e_recusado(self):
        processo = ProcessoFalso(0, impressoras=1)
        self.assertTrue(self.recursos.alocar(processo))
        self.assertFalse(self.recursos.alocar(processo))
        self.assertTrue(self.recursos.alocar(ProcessoFalso(1, impressoras=1)))

    def test_tempo_real_nao_pode_pedir_es(self):
        processo = ProcessoFalso(0, prioridade=0, impressoras=1)
        self.assertFalse(self.recursos.pedido_valido(processo))
        self.assertFalse(self.recursos.alocar(processo))

    def test_tempo_real_sem_es_e_aceito(self):
        self.assertTrue(self.recursos.alocar(ProcessoFalso(0, prioridade=0)))

    def test_pedido_maior_que_o_sistema_e_invalido(self):
        for pedido in ({"impressoras": 3}, {"scanners": 2},
                       {"modems": 2}, {"discos_sata": 3}, {"scanners": -1}):
            with self.subTest(pedido=pedido):
                processo = ProcessoFalso(0, **pedido)
                self.assertFalse(self.recursos.pedido_valido(processo))


if __name__ == "__main__":
    unittest.main()

"""Modulo de processos: dados e estado de cada processo do pseudo-SO."""

from dataclasses import dataclass, field

PRIORIDADE_TEMPO_REAL = 0
PRIORIDADE_USUARIO_MAXIMA = 1   # fila de usuario mais prioritaria
PRIORIDADE_USUARIO_MINIMA = 3   # fila de usuario menos prioritaria


@dataclass
class Processo:
    """Um processo lido de uma linha do processes.txt.

    Os oito primeiros campos (depois do pid) vem da entrada, na mesma ordem
    da especificacao. Os demais guardam o estado da execucao e sao
    preenchidos aqui, nunca pela leitura.

    Quanto menor a prioridade, mais prioritario o processo: 0 e tempo real
    e 1 a 3 sao as filas de usuario. Um processo de usuario que chega com
    prioridade maior que 3 e colocado na fila 3.
    """

    pid: int
    tempo_inicializacao: int
    prioridade: int
    tempo_processador: int
    max_frames: int
    impressoras: int = 0
    scanners: int = 0
    modems: int = 0
    discos_sata: int = 0

    prioridade_original: int = field(init=False)
    tempo_restante: int = field(init=False)
    tempo_em_espera: int = field(default=0, init=False)
    instrucoes_executadas: int = field(default=0, init=False)

    def __post_init__(self):
        self.prioridade_original = self.prioridade
        if not self.eh_tempo_real():
            self.prioridade = limitar_prioridade_usuario(self.prioridade)
        self.tempo_restante = self.tempo_processador

    def eh_tempo_real(self) -> bool:
        """Processos de tempo real tem prioridade 0 e nao sao preemptados."""
        return self.prioridade_original == PRIORIDADE_TEMPO_REAL

    def terminou(self) -> bool:
        """Diz se o processo ja usou todo o seu tempo de processador."""
        return self.tempo_restante <= 0

    def ja_iniciou(self) -> bool:
        """Diz se o processo ja recebeu a CPU alguma vez."""
        return self.instrucoes_executadas > 0

    def executar_instrucao(self) -> int:
        """Consome uma unidade de tempo (1 ms) e devolve o numero da instrucao.

        As instrucoes sao numeradas a partir de 1, como no exemplo da
        especificacao ("P0 instruction 1").
        """
        if self.terminou():
            raise RuntimeError(f"O processo {self.pid} ja terminou.")
        self.tempo_restante -= 1
        self.instrucoes_executadas += 1
        self.tempo_em_espera = 0
        return self.instrucoes_executadas


def limitar_prioridade_usuario(prioridade: int) -> int:
    """Encaixa a prioridade de um processo de usuario entre 1 e 3."""
    return max(PRIORIDADE_USUARIO_MAXIMA,
               min(prioridade, PRIORIDADE_USUARIO_MINIMA))

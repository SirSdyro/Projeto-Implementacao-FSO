"""Modulo de filas: fila global, fila de tempo real e tres filas de usuario."""

from collections import deque

from src.processo import (PRIORIDADE_USUARIO_MAXIMA, PRIORIDADE_USUARIO_MINIMA,
                          limitar_prioridade_usuario)

MAX_PROCESSOS = 1000
QUANTUM = 1                 # em ms (unidades de tempo da simulacao)
LIMITE_ENVELHECIMENTO = 5   # unidades de espera para subir uma fila


class GerenciadorFilas:
    """Organiza os processos entre a fila global e as filas de prontos.

    - Fila global: processos que ja chegaram, mas ainda nao foram admitidos
      (o despachante confere memoria e recursos antes de admitir).
    - Fila de tempo real (prioridade 0): FIFO, sem preempcao.
    - Filas de usuario (prioridades 1, 2 e 3): multiplas filas com
      realimentacao. Quem gasta o quantum desce uma fila; quem espera
      LIMITE_ENVELHECIMENTO unidades sobe uma fila (aging).

    Juntas, as filas guardam no maximo MAX_PROCESSOS processos.
    """

    def __init__(self):
        self._global = deque()
        self._tempo_real = deque()
        self._usuario = {
            prioridade: deque()
            for prioridade in range(PRIORIDADE_USUARIO_MAXIMA,
                                    PRIORIDADE_USUARIO_MINIMA + 1)
        }

    def entrar_na_fila_global(self, processo) -> bool:
        """Poe o processo na fila global. Devolve False se as filas estao cheias."""
        if self.quantidade() >= MAX_PROCESSOS:
            return False
        self._global.append(processo)
        return True

    def proximos_da_fila_global(self) -> list:
        """Candidatos a admissao, em ordem de chegada (copia da fila)."""
        return list(self._global)

    def admitir(self, processo) -> None:
        """Tira o processo da fila global e o poe na fila da sua prioridade."""
        self._global.remove(processo)
        self._fila_de(processo).append(processo)

    def remover_da_fila_global(self, processo) -> None:
        """Tira da fila global um processo que nunca podera ser admitido."""
        self._global.remove(processo)

    def proximo(self):
        """Tira e devolve quem recebe a CPU agora, ou None se nao ha prontos.

        Tempo real sempre vem antes; depois, a fila de usuario de menor numero.
        """
        if self._tempo_real:
            return self._tempo_real.popleft()
        for fila in self._usuario.values():
            if fila:
                return fila.popleft()
        return None

    def devolver(self, processo) -> None:
        """Reenfileira um processo que nao terminou.

        Usuario: gastou o quantum, entao desce uma fila (no maximo ate a 3).
        Tempo real: nao deveria ser devolvido (roda ate o fim); se for, volta
        para o inicio da fila para manter a ordem FIFO.
        """
        if processo.eh_tempo_real():
            self._tempo_real.appendleft(processo)
            return
        processo.prioridade = limitar_prioridade_usuario(processo.prioridade + 1)
        processo.tempo_em_espera = 0
        self._fila_de(processo).append(processo)

    def envelhecer(self) -> None:
        """Soma uma unidade de espera aos processos de usuario prontos.

        Quem chega a LIMITE_ENVELHECIMENTO sobe uma fila, o que evita
        starvation dos processos que estao nas filas 2 e 3.
        """
        for prioridade in range(PRIORIDADE_USUARIO_MAXIMA + 1,
                                PRIORIDADE_USUARIO_MINIMA + 1):
            for processo in list(self._usuario[prioridade]):
                processo.tempo_em_espera += 1
                if processo.tempo_em_espera >= LIMITE_ENVELHECIMENTO:
                    self._promover(processo)

    def tem_pronto(self) -> bool:
        """Diz se ha algum processo pronto para receber a CPU."""
        return bool(self._tempo_real) or any(self._usuario.values())

    def vazio(self) -> bool:
        """Diz se todas as filas, inclusive a global, estao vazias."""
        return self.quantidade() == 0

    def quantidade(self) -> int:
        """Total de processos em todas as filas."""
        return (len(self._global) + len(self._tempo_real)
                + sum(len(fila) for fila in self._usuario.values()))

    def _fila_de(self, processo) -> deque:
        if processo.eh_tempo_real():
            return self._tempo_real
        return self._usuario[processo.prioridade]

    def _promover(self, processo) -> None:
        """Move o processo de usuario para a fila logo acima da atual."""
        self._usuario[processo.prioridade].remove(processo)
        processo.prioridade -= 1
        processo.tempo_em_espera = 0
        self._usuario[processo.prioridade].append(processo)

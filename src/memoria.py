"""Gerenciador de memoria: particoes fixas de frames e LRU local."""

from collections import OrderedDict

TOTAL_FRAMES = 20
FRAMES_TEMPO_REAL = 8
FRAMES_USUARIO = TOTAL_FRAMES - FRAMES_TEMPO_REAL


class GerenciadorMemoria:
    """Controla os 20 frames de 1k da memoria principal.

    Frames 0 a 7 sao de tempo real e 8 a 19 de usuario, sem emprestimo
    entre as particoes. Cada processo recebe, ao ser admitido, a quantidade
    de frames do seu conjunto de trabalho e substitui paginas so dentro
    deles (LRU local).
    """

    def __init__(self):
        self._livres = {
            True: list(range(FRAMES_TEMPO_REAL)),
            False: list(range(FRAMES_TEMPO_REAL, TOTAL_FRAMES)),
        }
        self._frames_do_processo = {}  # pid -> lista de frames reservados
        self._paginas = {}             # pid -> OrderedDict pagina -> frame
        self._faltas = {}              # pid -> faltas (mantido apos liberar)

    @staticmethod
    def _tamanho_particao(processo) -> int:
        if processo.eh_tempo_real():
            return FRAMES_TEMPO_REAL
        return FRAMES_USUARIO

    def cabe_no_sistema(self, processo) -> bool:
        """Diz se o pedido cabe na particao do processo, mesmo vazia."""
        return 1 <= processo.max_frames <= self._tamanho_particao(processo)

    def pode_alocar(self, processo) -> bool:
        """Diz se ha frames livres suficientes agora na particao dele."""
        livres = self._livres[processo.eh_tempo_real()]
        return (processo.pid not in self._frames_do_processo
                and self.cabe_no_sistema(processo)
                and processo.max_frames <= len(livres))

    def alocar(self, processo) -> bool:
        """Reserva os frames do conjunto de trabalho, ou nenhum."""
        if not self.pode_alocar(processo):
            return False
        livres = self._livres[processo.eh_tempo_real()]
        reservados = livres[:processo.max_frames]
        del livres[:processo.max_frames]
        self._frames_do_processo[processo.pid] = reservados
        self._paginas[processo.pid] = OrderedDict()
        self._faltas[processo.pid] = 0
        return True

    def liberar(self, processo) -> None:
        """Devolve os frames do processo. A contagem de faltas e mantida."""
        reservados = self._frames_do_processo.pop(processo.pid, [])
        self._paginas.pop(processo.pid, None)
        if reservados:
            self._livres[processo.eh_tempo_real()].extend(reservados)
            self._livres[processo.eh_tempo_real()].sort()

    def frames_de(self, pid: int) -> list:
        """Frames fisicos reservados para o processo."""
        return list(self._frames_do_processo.get(pid, []))

    def pre_carregar(self, pid: int, pagina: int) -> None:
        """Carrega uma pagina sem contar falta (pre-carga da especificacao)."""
        self._carregar(pid, pagina)

    def referenciar(self, pid: int, pagina: int) -> bool:
        """Acessa uma pagina do processo. Devolve True se houve falta."""
        paginas = self._paginas[pid]
        if pagina in paginas:
            paginas.move_to_end(pagina)  # vira a mais recentemente usada
            return False
        self._carregar(pid, pagina)
        self._faltas[pid] += 1
        return True

    def executar_string(self, pid: int, referencias: list) -> int:
        """Roda a string de referencia inteira e devolve o total de faltas.

        A primeira pagina ja esta carregada (pre-carga) e nao conta falta.
        """
        if referencias and not self._paginas[pid]:
            self.pre_carregar(pid, referencias[0])
        for pagina in referencias:
            self.referenciar(pid, pagina)
        return self._faltas[pid]

    def faltas(self, pid: int) -> int:
        """Total de faltas de pagina do processo (0 se nunca rodou)."""
        return self._faltas.get(pid, 0)

    def _carregar(self, pid: int, pagina: int) -> None:
        """Poe a pagina num frame livre do processo ou no da LRU."""
        paginas = self._paginas[pid]
        frames = self._frames_do_processo[pid]
        if len(paginas) < len(frames):
            frame = frames[len(paginas)]
        else:
            _, frame = paginas.popitem(last=False)  # vitima: menos recente
        paginas[pagina] = frame

"""Gerenciador de E/S: alocacao exclusiva e sem preempcao dos dispositivos."""

import threading

DISPOSITIVOS = {
    "scanners": 1,
    "impressoras": 2,
    "modems": 1,
    "discos_sata": 2,
}


class GerenciadorRecursos:
    """Controla quais processos estao com quais dispositivos de E/S.

    Cada tipo de dispositivo tem um semaforo com uma permissao por unidade.
    A alocacao e "tudo ou nada": o processo recebe todo o pedido ou nada.
    """

    def __init__(self):
        self._semaforos = {
            tipo: threading.BoundedSemaphore(total)
            for tipo, total in DISPOSITIVOS.items()
        }
        self._livres = dict(DISPOSITIVOS)
        self._alocados = {}  
        self._trava = threading.RLock()

    def pedido_valido(self, processo) -> bool:
        """Diz se o pedido pode ser atendido em algum momento.

        Processos de tempo real nao podem pedir E/S. Os demais nao podem
        pedir quantidade negativa nem maior do que a existente.
        """
        pedido = self._pedido_de(processo)
        if processo.eh_tempo_real():
            return not any(pedido.values())
        return all(
            0 <= quantidade <= DISPOSITIVOS[tipo]
            for tipo, quantidade in pedido.items()
        )

    def pode_alocar(self, processo) -> bool:
        """Diz se todo o pedido esta livre agora."""
        with self._trava:
            if processo.pid in self._alocados or not self.pedido_valido(processo):
                return False
            return all(
                quantidade <= self._livres[tipo]
                for tipo, quantidade in self._pedido_de(processo).items()
            )

    def alocar(self, processo) -> bool:
        """Entrega todos os dispositivos pedidos, ou nenhum."""
        with self._trava:
            if not self.pode_alocar(processo):
                return False
            pedido = self._pedido_de(processo)
            for tipo, quantidade in pedido.items():
                self._ocupar(tipo, quantidade)
            self._alocados[processo.pid] = pedido
            return True

    def liberar(self, processo) -> None:
        """Devolve os dispositivos do processo, se ele tiver algum."""
        with self._trava:
            pedido = self._alocados.pop(processo.pid, {})
            for tipo, quantidade in pedido.items():
                self._devolver(tipo, quantidade)

    @staticmethod
    def _pedido_de(processo) -> dict:
        return {tipo: getattr(processo, tipo) for tipo in DISPOSITIVOS}

    def _ocupar(self, tipo: str, quantidade: int) -> None:
        for _ in range(quantidade):
            self._semaforos[tipo].acquire(blocking=False)
        self._livres[tipo] -= quantidade

    def _devolver(self, tipo: str, quantidade: int) -> None:
        for _ in range(quantidade):
            self._semaforos[tipo].release()
        self._livres[tipo] += quantidade

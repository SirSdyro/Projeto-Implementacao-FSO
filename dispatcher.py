"""Despachante: ponto de entrada e laco principal do pseudo-SO.

Uso: python3 dispatcher.py processes.txt files.txt string.txt

A simulacao avanca em unidades de tempo de 1 ms, em um unico fluxo de
execucao. A exclusividade dos dispositivos de E/S e garantida pelos
semaforos do GerenciadorRecursos.
"""

import sys

from src.arquivos import SistemaArquivos
from src.filas import GerenciadorFilas
from src.leitura import ErroEntrada, ler_arquivos, ler_processos, ler_strings
from src.memoria import GerenciadorMemoria
from src.recursos import GerenciadorRecursos


class Despachante:
    """Coordena filas, memoria e recursos ate todos os processos terminarem."""

    def __init__(self, processos: list, strings: list):
        if len(strings) < len(processos):
            raise ErroEntrada("Falta string de referencia para algum processo.")
        self._strings = strings
        self._futuros = sorted(
            processos, key=lambda p: (p.tempo_inicializacao, p.pid))
        self._filas = GerenciadorFilas()
        self._memoria = GerenciadorMemoria()
        self._recursos = GerenciadorRecursos()
        self._admitidos = {}  
        self._atual = None    
        self._relogio = 0

    def executar(self) -> dict:
        """Roda a simulacao e devolve os processos admitidos, por PID."""
        while self._futuros or self._atual or not self._filas.vazio():
            self._receber_chegadas()
            self._admitir_processos()
            self._usar_cpu()
            self._relogio += 1
        return self._admitidos

    def faltas_de_pagina(self) -> dict:
        """Total de faltas de pagina de cada processo admitido, em ordem de PID."""
        return {pid: self._memoria.faltas(pid)
                for pid in sorted(self._admitidos)}

    def _receber_chegadas(self) -> None:
        """Move para a fila global os processos que a hora de chegada passou."""
        while (self._futuros
               and self._futuros[0].tempo_inicializacao <= self._relogio):
            processo = self._futuros[0]
            if not self._cabe_no_sistema(processo):
                print(f"O processo {processo.pid} foi rejeitado: pede mais "
                      "memoria ou E/S do que pode receber.\n")
            elif not self._filas.entrar_na_fila_global(processo):
                return  
            self._futuros.pop(0)

    def _cabe_no_sistema(self, processo) -> bool:
        return (self._memoria.cabe_no_sistema(processo)
                and self._recursos.pedido_valido(processo))

    def _admitir_processos(self) -> None:
        """Admite quem tem memoria e recursos livres, na ordem de chegada."""
        for processo in self._filas.proximos_da_fila_global():
            if (self._memoria.pode_alocar(processo)
                    and self._recursos.pode_alocar(processo)):
                self._memoria.alocar(processo)
                self._recursos.alocar(processo)
                self._filas.admitir(processo)
                self._admitidos[processo.pid] = processo

    def _usar_cpu(self) -> None:
        """Executa uma unidade de tempo do processo da vez, se houver um."""
        if self._atual is None:
            self._atual = self._filas.proximo()
        if self._atual is not None:
            self._executar_instrucao(self._atual)
        self._filas.envelhecer()
        self._encerrar_turno()

    def _executar_instrucao(self, processo) -> None:
        if not processo.ja_iniciou():
            self._anunciar(processo)
        numero = processo.executar_instrucao()
        print(f"P{processo.pid} instruction {numero}")

    def _encerrar_turno(self) -> None:
        """Decide se o processo termina, volta para a fila ou segue na CPU."""
        processo = self._atual
        if processo is None:
            return
        if processo.terminou():
            self._finalizar(processo)
            self._atual = None
        elif not processo.eh_tempo_real():  
            self._filas.devolver(processo)
            self._atual = None

    def _finalizar(self, processo) -> None:
        print(f"P{processo.pid} return SIGINT\n")
        self._memoria.executar_string(processo.pid, self._strings[processo.pid])
        self._memoria.liberar(processo)
        self._recursos.liberar(processo)

    @staticmethod
    def _anunciar(processo) -> None:
        """Imprime os dados do processo na primeira vez que ele recebe a CPU."""
        print("dispatcher =>")
        for rotulo, valor in (
                ("PID", processo.pid),
                ("frames", processo.max_frames),
                ("priority", processo.prioridade_original),
                ("time", processo.tempo_processador),
                ("printers", processo.impressoras),
                ("scanners", processo.scanners),
                ("modems", processo.modems),
                ("drives", processo.discos_sata)):
            print(f"    {rotulo}: {valor}")
        print(f"\nprocess {processo.pid} =>")
        print(f"P{processo.pid} STARTED")


def imprimir_sistema_de_arquivos(sistema, operacoes: list,
                                 processos: dict) -> None:
    """Executa as operacoes na ordem do arquivo e mostra o mapa do disco."""
    print("Sistema de arquivos =>")
    for numero, operacao in enumerate(operacoes, start=1):
        print(f"Operação {numero} => {sistema.executar(operacao, processos)}\n")
    print("Mapa de ocupação do disco:")
    print(" ".join(str(bloco) for bloco in sistema.mapa()))


def imprimir_faltas(faltas: dict) -> None:
    print("\nNúmero de Faltas de Páginas por processo:")
    for pid, total in faltas.items():
        print(f"P{pid} = {total} faltas de páginas")


def simular(caminho_processos: str, caminho_arquivos: str,
            caminho_strings: str) -> None:
    """Le as entradas e executa o pseudo-SO do inicio ao fim."""
    processos = ler_processos(caminho_processos)
    total_blocos, segmentos, operacoes = ler_arquivos(caminho_arquivos)
    sistema = SistemaArquivos(total_blocos, segmentos)
    despachante = Despachante(processos, ler_strings(caminho_strings))
    admitidos = despachante.executar()
    imprimir_sistema_de_arquivos(sistema, operacoes, admitidos)
    imprimir_faltas(despachante.faltas_de_pagina())


def main(argumentos: list) -> int:
    if len(argumentos) != 3:
        print("Uso: python3 dispatcher.py processes.txt files.txt string.txt",
              file=sys.stderr)
        return 1
    try:
        simular(*argumentos)
    except (ErroEntrada, ValueError) as erro:
        print(f"Erro na entrada: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

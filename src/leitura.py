"""Leitura e validacao dos tres arquivos de entrada do pseudo-SO."""

from src.arquivos import Operacao
from src.processo import Processo

CAMPOS_POR_PROCESSO = 8
CAMPOS_POR_SEGMENTO = 3
CODIGO_CRIAR = 0
CODIGO_DELETAR = 1


class ErroEntrada(Exception):
    """Arquivo de entrada inexistente ou mal formado."""


def ler_processos(caminho: str) -> list:
    """Le um processo por linha. O PID segue a ordem das linhas, a partir de 0."""
    return [_criar_processo(pid, linha, caminho)
            for pid, linha in enumerate(_ler_linhas(caminho))]


def ler_arquivos(caminho: str) -> tuple:
    """Devolve (total de blocos, segmentos ocupados, operacoes).

    Cada segmento e uma tupla (nome, primeiro bloco, quantidade).
    """
    linhas = _ler_linhas(caminho)
    if len(linhas) < 2:
        raise ErroEntrada(f"{caminho}: faltam as duas primeiras linhas.")
    total_blocos = _inteiro(linhas[0][1], caminho, linhas[0][0])
    total_segmentos = _inteiro(linhas[1][1], caminho, linhas[1][0])
    fim_dos_segmentos = 2 + total_segmentos
    if total_segmentos < 0 or fim_dos_segmentos > len(linhas):
        raise ErroEntrada(f"{caminho}: quantidade de segmentos invalida.")
    segmentos = [_criar_segmento(linha, caminho)
                 for linha in linhas[2:fim_dos_segmentos]]
    operacoes = [_criar_operacao(linha, caminho)
                 for linha in linhas[fim_dos_segmentos:]]
    return total_blocos, segmentos, operacoes


def ler_strings(caminho: str) -> list:
    """Le uma string de referencia por linha, na ordem dos processos."""
    return [[_inteiro(pagina, caminho, numero)
             for pagina in texto.rstrip(", ").split(",")]
            for numero, texto in _ler_linhas(caminho)]


def _ler_linhas(caminho: str) -> list:
    """Devolve as linhas nao vazias como pares (numero da linha, texto)."""
    try:
        with open(caminho, encoding="utf-8-sig") as arquivo:
            return [(numero, texto.strip())
                    for numero, texto in enumerate(arquivo, start=1)
                    if texto.strip()]
    except (OSError, UnicodeDecodeError) as erro:
        raise ErroEntrada(f"Nao foi possivel ler {caminho}: {erro}") from erro


def _separar(texto: str) -> list:
    return [campo.strip() for campo in texto.split(",")]


def _inteiro(texto: str, caminho: str, numero: int) -> int:
    try:
        return int(texto)
    except ValueError as erro:
        raise ErroEntrada(
            f"{caminho}, linha {numero}: '{texto.strip()}' nao e um inteiro."
        ) from erro


def _criar_processo(pid: int, linha: tuple, caminho: str) -> Processo:
    numero, texto = linha
    valores = [_inteiro(campo, caminho, numero) for campo in _separar(texto)]
    if len(valores) != CAMPOS_POR_PROCESSO:
        raise ErroEntrada(
            f"{caminho}, linha {numero}: esperados {CAMPOS_POR_PROCESSO} campos.")
    chegada, prioridade, tempo_processador = valores[:3]
    if chegada < 0 or prioridade < 0 or tempo_processador < 1:
        raise ErroEntrada(
            f"{caminho}, linha {numero}: tempo ou prioridade invalidos.")
    return Processo(pid, *valores)


def _criar_segmento(linha: tuple, caminho: str) -> tuple:
    numero, texto = linha
    campos = _separar(texto)
    if len(campos) != CAMPOS_POR_SEGMENTO:
        raise ErroEntrada(f"{caminho}, linha {numero}: segmento mal formado.")
    nome, primeiro_bloco, quantidade = campos
    return (nome, _inteiro(primeiro_bloco, caminho, numero),
            _inteiro(quantidade, caminho, numero))


def _criar_operacao(linha: tuple, caminho: str) -> Operacao:
    """Criar tem 4 campos (com os blocos); deletar tem 3."""
    numero, texto = linha
    campos = _separar(texto)
    erro = ErroEntrada(f"{caminho}, linha {numero}: operacao mal formada.")
    if len(campos) not in (3, 4):
        raise erro
    pid = _inteiro(campos[0], caminho, numero)
    codigo = _inteiro(campos[1], caminho, numero)
    campos_esperados = {CODIGO_CRIAR: 4, CODIGO_DELETAR: 3}
    if campos_esperados.get(codigo) != len(campos):
        raise erro
    blocos = _inteiro(campos[3], caminho, numero) if codigo == CODIGO_CRIAR else 0
    return Operacao(pid, codigo, campos[2], blocos)

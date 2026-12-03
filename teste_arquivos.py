from arquivos import SistemaArquivos, Operacao


# Processo simplificado apenas para testar o filesystem
class ProcessoTeste:

    def __init__(self, pid, prioridade):
        self.pid = pid
        self.prioridade = prioridade

    def eh_tempo_real(self):
        return self.prioridade == 0


# Cria os processos
processos = {
    0: ProcessoTeste(0, 0),
    1: ProcessoTeste(1, 0)
}


# Configuração inicial do disco
total_blocos = 10

segmentos_iniciais = [
    ("X", 0, 2),
    ("Y", 3, 1),
    ("Z", 5, 3)
]


# Inicializa o sistema de arquivos
sistema = SistemaArquivos(
    total_blocos,
    segmentos_iniciais
)


# Operações de teste
operacoes = [
    Operacao(0, 0, "A", 5),
    Operacao(0, 1, "X"),
    Operacao(2, 0, "B", 2),
    Operacao(0, 0, "D", 3)
]


# Executa as operações
for numero, operacao in enumerate(operacoes, start=1):

    resultado = sistema.executar(
        operacao,
        processos
    )

    print(f"\nOperação {numero} => {resultado}")


# Exibe o mapa final
print("\nMapa de ocupação do disco:")
print(" ".join(map(str, sistema.mapa())))

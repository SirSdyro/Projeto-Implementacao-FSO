
# arquivos.py

from dataclasses import dataclass


@dataclass
class Operacao:
    """
    Representa uma operação do sistema de arquivos.

    codigo:
        0 = criar arquivo
        1 = deletar arquivo
    """

    pid: int
    codigo: int
    nome: str
    blocos: int = 0


class SistemaArquivos:
    """
    Gerenciador do sistema de arquivos.

    Utiliza alocação contígua com algoritmo First-Fit.
    Mantém o controle dos proprietários dos arquivos.
    """

    def __init__(self, total_blocos: int, segmentos_iniciais: list):
        """
        Inicializa o disco e carrega os segmentos ocupados.

        segmentos_iniciais:
            Lista de tuplas no formato:
            (nome, primeiro_bloco, quantidade)
        """

        if(total_blocos <= 0):
            raise ValueError("O disco precisa ter pelo menos um bloco.")

        self.total_blocos = int(total_blocos)

        # None representa um bloco livre.
        self.blocos = [None] * self.total_blocos

        # Dicionário de arquivos:
        # nome -> informações de localização e proprietário.
        self.arquivos = {}

        # Carrega os arquivos que já existem no disco.
        for segmento in segmentos_iniciais:

            if(len(segmento) != 3):
                raise ValueError("Segmento inicial inválido.")

            nome, primeiro_bloco, quantidade = segmento

            nome = str(nome).strip()
            primeiro_bloco = int(primeiro_bloco)
            quantidade = int(quantidade)

            if(not nome):
                raise ValueError("Nome de arquivo inválido.")

            if(nome in self.arquivos):
                raise ValueError(f"Arquivo duplicado: {nome}")

            if (primeiro_bloco < 0 or quantidade <= 0
                or primeiro_bloco + quantidade > self.total_blocos):
                raise ValueError(
                    f"Posição inválida para o arquivo {nome}."
                )

            # Verifica se os blocos já estão ocupados.
            for indice in range(primeiro_bloco, primeiro_bloco + quantidade):

                if(self.blocos[indice] is not None):
                    raise ValueError(
                        f"Sobreposição de blocos no arquivo {nome}."
                    )

            # Ocupa os blocos.
            for indice in range(
                primeiro_bloco,
                primeiro_bloco + quantidade
            ):
                self.blocos[indice] = nome

            # Arquivos iniciais não possuem proprietário conhecido.
            self.arquivos[nome] = {
                "inicio": primeiro_bloco,
                "quantidade": quantidade,
                "dono": None
            }


    def first_fit(self, quantidade: int) -> int:
        """
        Procura a primeira sequência de blocos livres.

        A busca sempre começa no bloco zero.

        Retorna:
            Índice do primeiro bloco disponível;
            -1 caso não exista espaço suficiente.
        """

        if(quantidade <= 0 or quantidade > self.total_blocos):
            return -1

        for inicio in range(self.total_blocos - quantidade + 1):

            disponivel = True

            for indice in range(inicio, inicio + quantidade):

                if(self.blocos[indice] is not None):
                    disponivel = False
                    break

            if(disponivel):
                return inicio

        return -1


    @staticmethod
    def formatar_blocos(blocos: list) -> str:
        """
        Formata os índices dos blocos.

        Exemplos:
            [0]       -> '0'
            [0, 1]    -> '0 e 1'
            [0, 1, 2] -> '0, 1 e 2'
        """

        if(len(blocos) == 1):
            return str(blocos[0])

        if(len(blocos) == 2):
            return f"{blocos[0]} e {blocos[1]}"

        return (", ".join(str(bloco) for bloco in blocos[:-1]) + f" e {blocos[-1]}")


    def criar(self, processo, nome: str, blocos: int) -> str:
        """
        Cria um arquivo utilizando alocação contígua First-Fit.

        Retorna uma mensagem de sucesso ou falha.
        """

        pid = processo.pid
        nome = str(nome).strip()
        blocos = int(blocos)

        # Verifica se o nome já está sendo utilizado.
        if(not nome):
            return "Falha\nNome de arquivo inválido."

        if(nome in self.arquivos):

            return (
                "Falha\n"
                f"O processo {pid} não pode criar o arquivo "
                f"{nome} porque ele já existe."
            )

        if(blocos <= 0):

            return (
                "Falha\n"
                f"O processo {pid} não pode criar o arquivo "
                f"{nome} porque a quantidade de blocos é inválida."
            )

        # Procura espaço disponível.
        inicio = self.first_fit(blocos)

        if(inicio == -1):

            return (
                "Falha\n"
                f"O processo {pid} não pode criar o arquivo "
                f"{nome} (falta de espaço)."
            )

        # Marca os blocos como ocupados.
        blocos_alocados = []

        for indice in range(inicio, inicio + blocos):

            self.blocos[indice] = nome
            blocos_alocados.append(indice)

        # Registra o arquivo e seu proprietário.
        self.arquivos[nome] = {
            "inicio": inicio,
            "quantidade": blocos,
            "dono": pid
        }

        formatado = self.formatar_blocos(blocos_alocados)

        return (
            "Sucesso\n"
            f"O processo {pid} criou o arquivo {nome} "
            f"(blocos {formatado})."
        )


    def deletar(self, processo, nome: str) -> str:
        """
        Deleta um arquivo e libera todos os seus blocos.

        Processos de tempo real podem deletar qualquer arquivo.
        Processos de usuários só podem deletar arquivos próprios.
        """

        pid = processo.pid
        nome = str(nome).strip()

        # Verifica se o arquivo existe.
        if(nome not in self.arquivos):

            return (
                "Falha\n"
                f"O processo {pid} não pode deletar o arquivo "
                f"{nome} porque ele não existe."
            )

        arquivo = self.arquivos[nome]

        # Verifica se o processo possui permissão.
        if(not processo.eh_tempo_real() and arquivo["dono"] != pid):

            return (
                "Falha\n"
                f"O processo {pid} não pode deletar o arquivo "
                f"{nome} porque não foi criado por ele."
            )

        inicio = arquivo["inicio"]
        quantidade = arquivo["quantidade"]

        # Libera todos os blocos ocupados.
        for indice in range(inicio, inicio + quantidade):
            self.blocos[indice] = None

        # Remove o registro do arquivo.
        del self.arquivos[nome]

        return (
            "Sucesso\n"
            f"O processo {pid} deletou o arquivo {nome}."
        )


    def executar(self, operacao: Operacao, processos: dict) -> str:
        """
        Executa uma operação solicitada por um processo.

        processos:
            Dicionário no formato PID -> Processo.

        Retorna a mensagem da operação.
        """

        pid = int(operacao.pid)

        # Verifica se o processo existe.
        processo = processos.get(pid)

        if(processo is None):

            return (
                "Falha\n"
                f"O processo {pid} não existe."
            )

        # Executa a operação solicitada.
        if(operacao.codigo == 0):

            return self.criar(processo, operacao.nome, operacao.blocos)

        elif(operacao.codigo == 1):

            return self.deletar(processo, operacao.nome)

        else:

            return (
                "Falha\n"
                "Código de operação inválido."
            )


    def mapa(self) -> list:
        """
        Retorna a ocupação atual do disco.

        Blocos vazios são representados por 0.
        """

        return [bloco if bloco is not None else 0 for bloco in self.blocos]

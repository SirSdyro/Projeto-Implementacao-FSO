class FileSystem:

    def __init__(self, entrada):

        # Informações gerais do disco
        self.blocosTotais = int(entrada[0])
        self.blocks = [None] * self.blocosTotais

        # Dicionário que armazena os arquivos existentes
        self.files = {}

        # Quantidade de segmentos inicialmente ocupados
        ocupados = int(entrada[1])

        if(self.blocosTotais <= 0):
            raise ValueError("Quantidade de blocos inválida")

        if(ocupados < 0 or len(entrada) < 2 + ocupados):
            raise ValueError("Arquivo de entrada inválido")

        # Carrega os arquivos que já existem no disco
        for i in range(2, 2 + ocupados):

            aux = [x.strip() for x in entrada[i].split(",")]

            if(len(aux) != 3):
                raise ValueError("Segmento de arquivo inválido")

            filename = aux[0]
            start = int(aux[1])
            size = int(aux[2])

            if(not filename or filename in self.files):
                raise ValueError(f"Nome de arquivo inválido ou duplicado: {filename}")

            if(start < 0 or size <= 0 or start + size > self.blocosTotais):
                raise ValueError(f"Posição inválida para o arquivo {filename}")

            # Verifica se os blocos estão disponíveis
            for block in range(start, start + size):

                if(self.blocks[block] is not None):
                    raise ValueError("Sobreposição de arquivos no disco")

            # Marca os blocos como ocupados
            for block in range(start, start + size):
                self.blocks[block] = filename

            # Registra as informações do arquivo
            # Arquivos iniciais não possuem proprietário conhecido
            self.files[filename] = {
                "start": start,
                "size": size,
                "owner": None
            }

        # Operações que serão realizadas posteriormente
        self.operations = entrada[2 + ocupados:]


    # Procura uma sequência contígua de blocos utilizando First-Fit
    def firstFit(self, size):

        if(size <= 0 or size > self.blocosTotais):
            return -1

        for start in range(self.blocosTotais - size + 1):

            available = True

            for i in range(start, start + size):

                if self.blocks[i] is not None:
                    available = False
                    break

            if(available):
                return start

        return -1


    # Obtém o PID de um processo
    def getPid(self, process):

        if(hasattr(process, "getPid")):
            return process.getPid()

        return process.pid


    # Verifica se o processo é de tempo real
    def isRealtime(self, process):

        if(hasattr(process, "getPriority")):
            return process.getPriority() == 0

        return process.priority == 0


    # Localiza um processo pelo PID
    # Aceita tanto listas quanto dicionários de processos
    def findProcess(self, processes, pid):

        if(isinstance(processes, dict)):
            return processes.get(pid)

        for process in processes:

            if(self.getPid(process) == pid):
                return process

        return None


    # Formata uma sequência de blocos para exibição
    def formatBlocks(self, blocks):

        if(len(blocks) == 1):
            return str(blocks[0])

        if(len(blocks) == 2):
            return f"{blocks[0]} e {blocks[1]}"

        return ", ".join(map(str, blocks[:-1])) + f" e {blocks[-1]}"


    # Cria um arquivo
    def createFile(self, process, filename, size):

        # Verifica se o arquivo já existe
        if(filename in self.files):

            return False, (
                f"O processo {self.getPid(process)} não pode criar "
                f"o arquivo {filename} porque ele já existe."
            )

        # Procura espaço livre no disco
        start = self.firstFit(size)

        if(start == -1):

            return False, (
                f"O processo {self.getPid(process)} não pode criar "
                f"o arquivo {filename} (falta de espaço)."
            )

        # Aloca os blocos encontrados
        allocated = []

        for i in range(start, start + size):

            self.blocks[i] = filename
            allocated.append(i)

        # Registra o arquivo e seu proprietário
        self.files[filename] = {
            "start": start,
            "size": size,
            "owner": self.getPid(process)
        }

        formatted = self.formatBlocks(allocated)

        return True, (
            f"O processo {self.getPid(process)} criou o arquivo "
            f"{filename} (blocos {formatted})."
        )


    # Deleta um arquivo
    def deleteFile(self, process, filename):

        # Verifica se o arquivo existe
        if(filename not in self.files):

            return False, (
                f"O processo {self.getPid(process)} não pode deletar "
                f"o arquivo {filename} porque ele não existe."
            )

        file = self.files[filename]

        # Processos de usuário só podem deletar seus próprios arquivos
        if(not self.isRealtime(process) and file["owner"] != self.getPid(process)):

            return False, (
                f"O processo {self.getPid(process)} não pode deletar "
                f"o arquivo {filename} porque não foi criado por ele."
            )

        # Libera os blocos ocupados pelo arquivo
        start = file["start"]
        size = file["size"]

        for i in range(start, start + size):
            self.blocks[i] = None

        # Remove o arquivo do registro
        del self.files[filename]

        return True, (
            f"O processo {self.getPid(process)} deletou o arquivo {filename}."
        )


    # Executa as operações descritas no arquivo de entrada
    def execute(self, processes):

        print("\nSistema de arquivos =>")

        for operation, line in enumerate(self.operations, start=1):

            aux = [x.strip() for x in line.split(",")]

            print(f"\nOperação {operation} =>", end=" ")

            try:

                if(len(aux) < 3):
                    raise ValueError("Quantidade de argumentos inválida")

                pid = int(aux[0])
                code = int(aux[1])
                filename = aux[2]

                if(not filename):
                    raise ValueError("Nome de arquivo inválido")

            except ValueError:

                print("Falha")
                print("Operação inválida.")
                continue

            # Verifica se o processo existe
            process = self.findProcess(processes, pid)

            if(process is None):

                print("Falha")
                print(f"O processo {pid} não existe.")
                continue

            try:

                if(code == 0):

                    if(len(aux) != 4):
                        raise ValueError("Quantidade de argumentos inválida")

                    size = int(aux[3])

                    if(size <= 0):
                        raise ValueError("Tamanho inválido")

                    success, message = self.createFile(process, filename, size)

                elif(code == 1):

                    if(len(aux) != 3):
                        raise ValueError("Quantidade de argumentos inválida")

                    success, message = self.deleteFile(process, filename)

                else:

                    success = False
                    message = "Código de operação inválido."

            except ValueError:

                success = False
                message = "Parâmetros da operação inválidos."

            print("Sucesso" if success else "Falha")
            print(message)

        # Exibe o estado final do disco
        self.showDisk()


    # Exibe o mapa de ocupação do disco
    def showDisk(self):

        print("\nMapa de ocupação do disco:")

        result = [str(block) if block is not None else "0" for block in self.blocks]

        print(" ".join(result))

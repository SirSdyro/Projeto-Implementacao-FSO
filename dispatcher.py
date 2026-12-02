import sys

from process import Process
from filesystem import FileSystem

# Lê os processos do arquivo
def readProcesses(filename, references=None):

    processes = []

    with open(filename, "r") as file:

        lines = [line.strip() for line in file if line.strip()]

    for pid, line in enumerate(lines):

        args = [int(x.strip()) for x in line.split(",")]

        if(len(args) != 8):

            raise ValueError(f"Dados inválidos na linha do processo {pid}")

        # Se não foram fornecidas referências,
        # o processo recebe uma lista vazia.
        if(references is None):
            pageReferences = []
        else:
            pageReferences = references[pid]

        process = Process(pid, *args, pageReferences=pageReferences)

        processes.append(process)

    return processes


# Lê as strings de referência de páginas
def readReferences(filename, processCount):

    references = []

    with open(filename, "r") as file:

        lines = file.read().splitlines()

    if(len(lines) != processCount):

        raise ValueError("A quantidade de linhas de string.txt " "deve ser igual à quantidade de processos.")

    for line in lines:

        if(not line.strip()):

            references.append([])
            continue

        pages = [int(x.strip()) for x in line.split(",")]

        references.append(pages)

    return references


# Lê o arquivo do sistema de arquivos
def readFiles(filename):

    with open(filename, "r") as file:

        return [line.strip() for line in file if line.strip()]


# Executa somente o sistema de arquivos
def testFilesystem(processFilename, fileFilename):

    print("Modo de teste: Sistema de Arquivos")

    # Lê os processos sem precisar de string.txt
    processes = readProcesses(processFilename)

    # Lê as informações do disco e suas operações
    fileData = readFiles(fileFilename)

    # Inicializa o sistema de arquivos
    filesystem = FileSystem(fileData)

    # Executa as operações
    filesystem.execute(processes)


# Executa o pseudo-SO completo
def runSystem(processFilename, fileFilename, stringFilename):

    # Imports necessários apenas para a execução completa
    from queues import ProcessQueues
    from memory import MemoryManager
    from resources import ResourceManager
    from scheduler import Scheduler

    # Lê os dados dos processos
    processData = readProcessesData(processFilename)

    # Lê as strings de referência
    references = readReferences(stringFilename, len(processData))

    # Cria os processos
    processes = readProcesses(processFilename, references)

    # Inicializa os gerenciadores
    queues = ProcessQueues()
    memory = MemoryManager()
    resources = ResourceManager()

    # Inicializa o escalonador
    scheduler = Scheduler(queues, memory, resources)

    # Executa todos os processos
    scheduler.run(processes)

    # Inicializa o sistema de arquivos
    fileData = readFiles(fileFilename)
    filesystem = FileSystem(fileData)

    # Executa as operações dos processos
    filesystem.execute(processes)

    # Exibe o relatório de page faults
    print("\nNúmero de Faltas de Páginas por processo:")

    for process in processes:

        print(
            f"P{process.pid} = "
            f"{process.pageFaults} faltas de páginas"
        )


# Lê os dados dos processos sem instanciar objetos
def readProcessesData(filename):

    data = []

    with open(filename, "r") as file:

        for line in file:

            if line.strip():

                args = [
                    int(x.strip())
                    for x in line.split(",")
                ]

                if(len(args) != 8):
                    raise ValueError("Linha de processo inválida")

                data.append(args)

    return data


# Programa principal
def main():

    args = sys.argv[1:]

    # Modo de teste do sistema de arquivos
    if args and args[0] == "--test-filesystem":

        if len(args) != 3:

            print(
                "Uso: python dispatcher.py "
                "--test-filesystem processes.txt files.txt"
            )

            return

        testFilesystem(args[1], args[2])

    # Execução completa do pseudo-SO
    elif len(args) == 3:

        runSystem(args[0],args[1],args[2])

    else:

        print("Uso para execução completa:")
        print(
            "python dispatcher.py "
            "processes.txt files.txt string.txt"
        )

        print("\nUso para testar somente o filesystem:")
        print(
            "python dispatcher.py "
            "--test-filesystem processes.txt files.txt"
        )


if __name__ == "__main__":
    main()

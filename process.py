class Process:

    def __init__(
        self, pid, start, priority, cpuTime, frameSet,
        printer, scanner, modem, sata, pageReferences=None
    ):

        # Informações recebidas do arquivo
        self.pid = int(pid)
        self.start = int(start)
        self.priority = int(priority)
        self.cpuTime = int(cpuTime)
        self.frameSet = int(frameSet)

        self.printer = int(printer)
        self.scanner = int(scanner)
        self.modem = int(modem)
        self.sata = int(sata)

        # Validação dos dados
        if self.priority not in (0, 1, 2, 3):
            raise ValueError("Prioridade inválida")

        if self.start < 0 or self.cpuTime < 0:
            raise ValueError("Tempo inválido")

        if self.frameSet < 1:
            raise ValueError("O processo precisa de pelo menos um frame")

        requests = (
            self.printer,
            self.scanner,
            self.modem,
            self.sata
        )

        if any(x not in (0, 1) for x in requests):
            raise ValueError("Requisições de recursos devem ser 0 ou 1")

        if self.isRealtime and any(requests):
            raise ValueError(
                "Processos de tempo real não podem solicitar recursos de E/S"
            )

        # Referências das páginas
        if pageReferences is None:
            self.pageReferences = []
        else:
            self.pageReferences = [int(p) for p in pageReferences]

        # Controle da execução
        self.remainingTime = self.cpuTime
        self.instructionCount = 0
        self.status = "NEW"

        # Prioridade atual nas filas de usuários
        self.queueLevel = self.priority

        # Controle de espera
        self.waitingTime = 0

        # Controle de memória
        self.memoryFrames = []
        self.residentPages = {}
        self.pageFaults = 0

        # Controle de recursos
        self.allocatedResources = {}
        self.resourcesAcquired = False

    @property
    def isRealtime(self):
        return self.priority == 0

    def getPid(self):
        return self.pid

    def getStart(self):
        return self.start

    def getPriority(self):
        return self.priority

    def getCpuTime(self):
        return self.cpuTime

    def getFrameSet(self):
        return self.frameSet

    def getPrinter(self):
        return self.printer

    def getScanner(self):
        return self.scanner

    def getModem(self):
        return self.modem

    def getSata(self):
        return self.sata

    def __str__(self):

        return (
            f"PID: {self.pid}\n"
            f"frames: {self.frameSet}\n"
            f"priority: {self.priority}\n"
            f"time: {self.cpuTime}\n"
            f"printers: {self.printer}\n"
            f"scanners: {self.scanner}\n"
            f"modems: {self.modem}\n"
            f"drives: {self.sata}"
        )

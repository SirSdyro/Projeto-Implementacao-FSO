class Scheduler:

    def __init__(self, queues, memory, resources):

        self.queues = queues
        self.memory = memory
        self.resources = resources

        # Relógio lógico do sistema
        self.clock = 0

        # Processos que ainda não chegaram
        self.pending = []

        # Processos aguardando memória ou recursos
        self.waiting = []

        # PIDs dos processos que já começaram a executar
        self.started = set()

    # Verifica se há processos que chegaram
    def admitArrivals(self):

        while (self.pending and self.pending[0].start <= self.clock):

            process = self.pending.pop(0)

            print("\ndispatcher =>")
            print(process)

            # Verifica se o processo pode ser admitido
            if(not self.tryAdmit(process)):
                self.waiting.append(process)

    # Tenta admitir um processo na fila de prontos
    def tryAdmit(self, process):

        # Primeiro verifica a disponibilidade de memória
        if(not self.memory.allocate(process)):

            process.status = "WAITING_MEMORY"
            return False

        # Depois verifica a disponibilidade dos recursos
        if(not self.resources.acquire(process)):

            # Se não conseguir os recursos, libera a memória
            self.memory.release(process)

            process.status = "WAITING_RESOURCES"
            return False

        # O processo conseguiu todos os recursos necessários
        process.resourcesAcquired = True

        # Simula a string de referência de páginas
        self.memory.simulateReferences(process)

        # Insere o processo na fila de prontos
        self.queues.enqueue(process)

        return True

    # Tenta admitir novamente os processos bloqueados
    def retryWaiting(self):

        for process in self.waiting[:]:

            if(self.tryAdmit(process)):

                self.waiting.remove(process)

    # Libera os recursos e a memória de um processo
    def releaseProcess(self, process):

        self.resources.release(process)
        self.memory.release(process)

        process.resourcesAcquired = False
        process.status = "FINISHED"

    # Executa um processo
    def executeProcess(self, process):

        # Exibe a mensagem de início somente uma vez
        if(process.pid not in self.started):

            print(f"\nprocess {process.pid} =>")
            print(f"P{process.pid} STARTED")

            self.started.add(process.pid)

        process.status = "RUNNING"

        # Processos de tempo real não possuem preempção.
        # Processos de usuários possuem quantum de 1 ms.
        if(process.isRealtime):

            duration = process.remainingTime

        else:

            duration = min(1, process.remainingTime)

        # Executa as instruções
        for _ in range(duration):

            process.instructionCount += 1

            print(
                f"P{process.pid} instruction "
                f"{process.instructionCount}"
            )

            process.remainingTime -= 1
            self.clock += 1

            # Processos que chegaram durante a execução
            # são admitidos, mas não interrompem o atual.
            self.admitArrivals()
            self.retryWaiting()

            # Atualiza o aging das filas de usuários
            self.queues.aging()

        # Verifica se o processo terminou
        if(process.remainingTime == 0):

            print(f"P{process.pid} return SIGINT")

            self.releaseProcess(process)

        else:

            # Devolve a CPU e retorna à fila de prontos
            self.queues.requeue(process)

    # Executa o escalonamento de todos os processos
    def run(self, processes):

        self.clock = 0
        self.started.clear()
        self.waiting = []

        # Organiza os processos pelo horário de chegada.
        # Em caso de empate, utiliza o PID.
        self.pending = sorted(
            processes,
            key=lambda p: (p.start, p.pid)
        )

        # Verifica os limites das regiões de memória
        for process in processes:

            limit = 8 if process.isRealtime else 12

            if(process.frameSet > limit):

                raise ValueError(
                    f"O processo {process.pid} solicita "
                    f"{process.frameSet} frames, mas sua região "
                    f"possui apenas {limit}."
                )

        # Continua enquanto existirem processos pendentes,
        # bloqueados ou nas filas de prontos.
        while (
            self.pending
            or self.waiting
            or not self.queues.isEmpty()
        ):

            # Admite processos que chegaram
            self.admitArrivals()

            # Tenta desbloquear processos
            self.retryWaiting()

            # Seleciona o próximo processo
            current = self.queues.getNext()

            # Caso não haja processos prontos
            if current is None:

                # Aguarda o próximo horário de chegada
                if self.pending:

                    self.clock = max(
                        self.clock,
                        self.pending[0].start
                    )

                    continue

                # Não há processos capazes de liberar
                # os recursos necessários.
                if self.waiting:

                    raise RuntimeError(
                        "Não foi possível admitir os processos "
                        "bloqueados. Verifique a memória e os recursos."
                    )

                break

            # Executa o processo selecionado
            self.executeProcess(current)

            # Tenta admitir processos que chegaram e
            # desbloquear processos após uma finalização.
            self.admitArrivals()
            self.retryWaiting()

        print("\nTodos os processos foram finalizados.")
        print(f"Tempo total de execução: {self.clock} ms")

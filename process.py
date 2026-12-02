class Process:
    def __init__(self,pid,start,priority,cpuTime,frameSet,printer,scanner,modem,sata):
        self.pid = int(pid)
        self.start = int(start)
        self.priority = int(priority)
        self.cpuTime = int(cpuTime)
        self.frameSet = int(frameSet)
        self.printer = int(printer)
        self.scanner = int(scanner)
        self.modem = int(modem)
        self.sata = int(sata)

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
        return f"PID: {self.pid}\nframes: {self.frameSet}\npriority: {self.priority}\ntime: {self.cpuTime}\nprinters: {self.printer}\nscanners: {self.scanner}\nmodems: {self.modem}\ndrivers: {self.sata}"
import sys
import process
import filesystem

test = []
pid = 0

with open(sys.argv[1], 'r') as processes:
    for line in processes:
        args = line.strip().split(",")
        aux = process.Process(pid,args[0],args[1],args[2],
        args[3],args[4],args[5],args[6],args[7])
        test.append(aux)
        pid+=1
        print(aux)

with open(sys.argv[2], 'r') as files:
        entrada = files.read().strip().split("\n")

filesystem.fileSystem(entrada, test)
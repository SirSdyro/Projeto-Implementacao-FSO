import sys

def alocacaoCheck(blocos, tam):
    espaco = 0
    index = 0
    for i in range(0,len(blocos)):
        if(blocos[i] != 0):
            espaco = 0
        elif(blocos[i] == 0 and espaco == 0):
            index = i
            espaco += 1
        elif(blocos[i] == 0):
            espaco += 1
        if(espaco == tam):
            return index
    return -1 

def fileSystem(entrada, test):
    blocos = [0]*int(entrada[0])
    print(blocos)
    for i in range(2,2+int(entrada[1])):
        aux = entrada[i].split(",")
        filename = aux[0]
        fileStart = int(aux[1])
        fileLen = int(aux[2])
        for i in range(fileStart,fileStart+fileLen):
            blocos[i] = filename
    print(blocos)
    op = 1
    for i in range(2+int(entrada[1]),len(entrada)):
        aux2 = entrada[i].replace(" ", "").split(",")
        if(int(aux2[0]) >= len(test)):
            print(f"Operacao {op} => Falha")
            print(f"O processo {aux2[0]} nao existe")
        else:
            if(aux2[1] == '0'):
                result = alocacaoCheck(blocos,int(aux2[3]))
                if(result != -1):
                    blocosAlocados = []
                    for i in range(result,result+int(aux2[3])):
                        blocosAlocados.append(i)
                        blocos[i] = aux2[2]
                    print(f"Operacao {op} => Sucesso")
                    print(f"O processo {aux2[0]} criou o arquivo {aux2[2]} (blocos {blocosAlocados})")
                else:
                    print(f"Operacao {op} => Falha")
                    print(f"O processo {aux2[0]} não pode criar o arquivo {aux2[2]} (falta de espaço)")
            elif(aux2[1] == '1'):
                existe = False
                for i in range(len(blocos)):
                    if(blocos[i] == aux2[2]):
                        blocos[i] = 0
                        existe = True
                if(existe):
                    print(f"Operacao {op} => Sucesso")
                    print(f"O processo {aux2[0]} deletou o arquivo {aux2[2]}")
                else:
                    print(f"Operacao {op} => Falha")
                    print(f"O processo {aux2[0]} não pode deletar o arquivo {aux2[2]} porque ele não existe.")
        print(blocos)
        op+=1
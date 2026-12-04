# Projeto-Implementa-o-FSO
Projeto de implementação da matéria FSO do curso de CiC da UNB

## Estrutura

```
.
├── dispatcher.py   # (a criar) ponto de entrada, fica na raiz
├── src/            # módulos do pseudo-SO (arquivos, memoria, recursos, ...)
├── tests/          # testes unittest (test_*.py) e exemplo_arquivos.py
└── exemplos/       # processes.txt, files.txt e string.txt da especificação
```

Os módulos são importados como `from src.memoria import GerenciadorMemoria`.

## Comandos (rodar da raiz, Python 3.10+)

```
python3 dispatcher.py exemplos/processes.txt exemplos/files.txt exemplos/string.txt
python3 -m unittest discover -s tests -t .
python3 -m tests.exemplo_arquivos
```

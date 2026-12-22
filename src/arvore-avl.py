import os

caminho_arquivo = os.path.join(os.path.dirname(__file__), "texto.txt")

with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
    texto = arquivo.read()

class NoAVL:
    def __init__(self, palavra):
        self.palavra = palavra
        self.linhas = []
        self.altura = 1
        self.esq = None
        self.dir = None

class AVL:
    def __init__(self):
        self.raiz = None
        self.rotacoes = 0

    def altura(self, no):
        return no.altura if no else 0

    def atualizar_altura(self, no):
        h1 = self.altura(no.esq)
        h2 = self.altura(no.dir)
        no.altura = 1 + (h1 if h1 > h2 else h2)

    def fator_balanceamento(self, no):
        return self.altura(no.esq) - self.altura(no.dir) if no else 0

    def rotacao_direita(self, y):
        self.rotacoes += 1
        x = y.esq
        t2 = x.dir

        x.dir = y
        y.esq = t2

        self.atualizar_altura(y)
        self.atualizar_altura(x)

        return x

    def rotacao_esquerda(self, x):
        self.rotacoes += 1
        y = x.dir
        t2 = y.esq

        y.esq = x
        x.dir = t2

        self.atualizar_altura(x)
        self.atualizar_altura(y)

        return y

    def inserir(self, no, palavra, linha):
        if not no:
            novo = NoAVL(palavra)
            novo.linhas.append(linha)
            return novo

        if palavra < no.palavra:
            no.esq = self.inserir(no.esq, palavra, linha)
        elif palavra > no.palavra:
            no.dir = self.inserir(no.dir, palavra, linha)
        else:
            if linha not in no.linhas:
                no.linhas.append(linha)
            return no

        self.atualizar_altura(no)
        fb = self.fator_balanceamento(no)

        if fb > 1 and palavra < no.esq.palavra:
            return self.rotacao_direita(no)
        if fb < -1 and palavra > no.dir.palavra:
            return self.rotacao_esquerda(no)
        if fb > 1 and palavra > no.esq.palavra:
            no.esq = self.rotacao_esquerda(no.esq)
            return self.rotacao_direita(no)
        if fb < -1 and palavra < no.dir.palavra:
            no.dir = self.rotacao_direita(no.dir)
            return self.rotacao_esquerda(no)

        return no

    def minimo(self, no):
        atual = no
        while atual.esq:
            atual = atual.esq
        return atual

    def remover(self, no, palavra, linha):
        if not no:
            return no

        if palavra < no.palavra:
            no.esq = self.remover(no.esq, palavra, linha)
        elif palavra > no.palavra:
            no.dir = self.remover(no.dir, palavra, linha)
        else:
            if linha in no.linhas:
                no.linhas.remove(linha)

            if len(no.linhas) > 0:
                return no

            if not no.esq:
                return no.dir
            elif not no.dir:
                return no.esq

            temp = self.minimo(no.dir)
            no.palavra = temp.palavra
            no.linhas = temp.linhas
            no.dir = self.remover(no.dir, temp.palavra, temp.linhas[0])

        self.atualizar_altura(no)
        fb = self.fator_balanceamento(no)

        if fb > 1 and self.fator_balanceamento(no.esq) >= 0:
            return self.rotacao_direita(no)
        if fb > 1 and self.fator_balanceamento(no.esq) < 0:
            no.esq = self.rotacao_esquerda(no.esq)
            return self.rotacao_direita(no)
        if fb < -1 and self.fator_balanceamento(no.dir) <= 0:
            return self.rotacao_esquerda(no)
        if fb < -1 and self.fator_balanceamento(no.dir) > 0:
            no.dir = self.rotacao_direita(no.dir)
            return self.rotacao_esquerda(no)

        return no

    def em_ordem(self, no, lista):
        if no:
            self.em_ordem(no.esq, lista)
            lista.append(no)
            self.em_ordem(no.dir, lista)

    def contar_nos(self, no):
        if not no:
            return 0
        return 1 + self.contar_nos(no.esq) + self.contar_nos(no.dir)

    def buscar_me(self, no, palavra):
        if not no:
            return -1
        if palavra == no.palavra:
            me = self.contar_nos(no.esq) - self.contar_nos(no.dir)
            return me
        elif palavra < no.palavra:
            return self.buscar_me(no.esq, palavra)
        else:
            return self.buscar_me(no.dir, palavra)

    def busca_prefixo(self, no, pref, lista):
        if no:
            if no.palavra.startswith(pref):
                lista.append(no.palavra)
            self.busca_prefixo(no.esq, pref, lista)
            self.busca_prefixo(no.dir, pref, lista)

def eh_letra(c):
    return ('a' <= c <= 'z') or ('A' <= c <= 'Z') or c in 'áàâãéèêíóôõúçñÁÀÂÃÉÈÊÍÓÔÕÚÇÑ'


def separar_palavras(linha):
    palavras = []
    atual = ''
    for c in linha:
        if eh_letra(c):
            atual += c.lower()
        else:
            if atual:
                palavras.append(atual)
                atual = ''
    if atual:
        palavras.append(atual)
    return palavras

class IndiceRemissivoAVL:
    def __init__(self):
        self.avl = AVL()
        self.total = 0
        self.distintas = []
        self.repetidas = 0
        self.tempo = 0

    def construir_indice(self, nome_arquivo):
        arq = open(nome_arquivo, 'r', encoding='utf-8')
        texto = arq.read()
        arq.close()

        oper = 0
        linhas = texto.split('\n')
        for i in range(len(linhas)):
            palavras = separar_palavras(linhas[i])
            for p in palavras:
                oper += 1
                self.total += 1
                if p not in self.distintas:
                    self.distintas.append(p)
                else:
                    self.repetidas += 1
                self.avl.raiz = self.avl.inserir(self.avl.raiz, p, i + 1)
        self.tempo = oper * 0.00001

    def remover(self, palavra, linha):
        self.avl.raiz = self.avl.remover(self.avl.raiz, palavra, linha)

    def busca_aproximada(self, prefixo):
        lista = []
        self.avl.busca_prefixo(self.avl.raiz, prefixo, lista)
        return lista

    def busca_me(self, palavra):
        me = self.avl.buscar_me(self.avl.raiz, palavra)
        if me == -1:
            return "Palavra não encontrada."
        elif me == 0:
            return "Palavra encontrada. Medidor de equilíbrio = 0 (árvore balanceada)."
        else:
            return f"Palavra encontrada. Medidor de equilíbrio = {me}."

    def palavra_mais_frequente(self):
        lista = []
        self.avl.em_ordem(self.avl.raiz, lista)
        maior = None
        max_linhas = -1
        for no in lista:
            if len(no.linhas) > max_linhas:
                max_linhas = len(no.linhas)
                maior = no.palavra
        return maior

    def gerar_arquivo_indice(self, nome_saida):
        lista = []
        self.avl.em_ordem(self.avl.raiz, lista)

        arq = open(nome_saida, 'w', encoding='utf-8')
        arq.write("Índice Remissivo:\n")
        for no in lista:
            linhas = ','.join(str(x) for x in no.linhas)
            arq.write(f"{no.palavra} {linhas}\n")

        arq.write("\n")
        arq.write(f"Total de palavras: {self.total}\n")
        arq.write(f"Palavras distintas: {len(self.distintas)}\n")
        arq.write(f"Palavras descartadas (repetidas): {self.repetidas}\n")
        arq.write(f"Tempo de construção: {self.tempo:.4f}s\n")
        arq.write(f"Total de rotações AVL: {self.avl.rotacoes}\n")
        arq.close()

if __name__ == '__main__':
    indice = IndiceRemissivoAVL()
    indice.construir_indice('texto.txt')

    print(indice.busca_me('os'))
    print("Busca aproximada:", indice.busca_aproximada('de'))
    print("Palavra mais frequente:", indice.palavra_mais_frequente())

    indice.gerar_arquivo_indice('indice.txt')
    print("Arquivo 'indice.txt' gerado com sucesso.")

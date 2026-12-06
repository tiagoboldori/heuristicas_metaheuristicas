"""Subset Sum. Execute com: python subset_sum.py (Python 3.8+)."""
import math
import random
import statistics

# Instâncias do enunciado: alvo e valores, na ordem original.
INSTANCIAS = [
    (10, [2, 4, 6, 8]),
    (26, [3, 7, 8, 12, 15, 18]),
    (55, [5, 10, 15, 20, 25, 30, 35, 40]),
    (123, [12, 19, 24, 33, 41, 50, 58, 62, 70, 85]),
    (250, [22, 38, 45, 51, 60, 67, 72, 80, 89, 95, 105, 112]),
    (415, [14, 28, 35, 42, 56, 63, 78, 85, 91, 104, 118, 127, 135, 142, 150]),
    (780, [23, 31, 45, 52, 68, 75, 84, 96, 103, 115, 124, 136, 148, 152, 165, 172, 186, 194, 205, 218]),
    (1500, [18, 25, 34, 41, 49, 58, 62, 75, 83, 91, 105, 114, 122, 136, 143, 157, 165, 178, 185, 192, 206, 215, 228, 235, 244, 256, 263, 275, 281, 294]),
    (3200, [42, 55, 68, 74, 85, 96, 102, 115, 128, 134, 147, 156, 168, 175, 189, 196, 208, 215, 227, 239, 245, 258, 266, 278, 287, 295, 308, 316, 325, 338, 345, 357, 368, 375, 388, 396, 405, 418, 427, 436]),
    (5000, [51, 63, 75, 88, 94, 106, 118, 125, 137, 149, 158, 166, 179, 185, 197, 208, 214, 226, 238, 247, 255, 269, 276, 288, 295, 307, 319, 328, 341, 352, 364, 375, 386, 398, 405, 417, 429, 436, 448, 455, 467, 478, 489, 496, 508, 515, 527, 538, 546, 559]),
]

# Temperatura inicial, temperatura final e fator de resfriamento.
PERFIS = [(20, 0.1, 0.96), (60, 0.1, 0.985), (120, 0.1, 0.995)]
SEMENTES = range(30)


def first_fit(valores, alvo):
    itens = []
    soma = 0
    for valor in valores:
        if soma + valor <= alvo:
            itens.append(valor)
            soma += valor
    return itens


def inicial(valores, alvo, rng):
    ordem = list(range(len(valores)))
    rng.shuffle(ordem)
    dentro = set()
    soma = 0
    for i in ordem:
        if soma + valores[i] <= alvo and rng.random() < 0.5:
            dentro.add(i)
            soma += valores[i]
    return dentro, soma


def aplicar(dentro, sai, entra):
    if sai is not None:
        dentro.remove(sai)
    if entra is not None:
        dentro.add(entra)


def encosta(valores, alvo, semente):
    dentro, soma = inicial(valores, alvo, random.Random(semente))
    rodadas = 0
    while soma < alvo:
        rodadas += 1
        melhor = soma
        # Remover sozinho sempre reduz a soma, pois os valores são positivos.
        for j, valor in enumerate(valores):
            if j in dentro:
                continue
            for i in [None] + sorted(dentro):
                candidata = soma + valor - (0 if i is None else valores[i])
                if melhor < candidata <= alvo:
                    melhor, movimento = candidata, (i, j)
        if melhor == soma:
            break
        aplicar(dentro, *movimento)
        soma = melhor
    return sorted(valores[i] for i in dentro), rodadas


def tempera(valores, alvo, semente, perfil):
    rng = random.Random(semente)
    dentro, soma = inicial(valores, alvo, rng)
    melhor, recorde = dentro.copy(), soma
    temp, limite, fator = perfil
    passos = 0
    while temp > limite and recorde < alvo:
        passos += 1
        # Um índice alterna inclusão/remoção. Dois permitem a troca.
        i = rng.randrange(len(valores))
        sai, entra = (i, None) if i in dentro else (None, i)
        valido = True
        if rng.random() < 0.5:
            j = rng.randrange(len(valores))
            valido = (i in dentro) != (j in dentro)
            sai, entra = (i, j) if i in dentro else (j, i)
        if valido:
            delta = (valores[entra] if entra is not None else 0) - (
                valores[sai] if sai is not None else 0)
            if soma + delta <= alvo and (delta >= 0 or rng.random() < math.exp(delta / temp)):
                aplicar(dentro, sai, entra)
                soma += delta
                if soma > recorde:
                    melhor, recorde = dentro.copy(), soma
        temp *= fator
    return sorted(valores[i] for i in melhor), passos


def exato(valores, alvo):
    # A atualização descendente impede reutilizar um item na mesma rodada.
    pai = {0: None}
    for valor in valores:
        for soma in range(alvo, valor - 1, -1):
            if soma not in pai and soma - valor in pai:
                pai[soma] = valor
    soma = max(pai)
    itens = []
    while soma:
        itens.append(pai[soma])
        soma -= pai[soma]
    return sorted(itens)


def executar():
    resumo = []
    for perfil in PERFIS:
        gaps, passos = [], []
        for alvo, valores in INSTANCIAS:
            for semente in SEMENTES:
                itens, n = tempera(valores, alvo, semente, perfil)
                gaps.append(alvo - sum(itens))
                passos.append(n)
        acertos = gaps.count(0)
        resumo.append((acertos, -statistics.mean(gaps), -statistics.mean(passos), perfil))
        print('Perfil, exatas, diferença média, passos médios:', perfil, acertos,
              statistics.mean(gaps), statistics.mean(passos))
    escolhido = max(resumo)[-1]
    for k, (alvo, valores) in enumerate(INSTANCIAS, 1):
        ff = first_fit(valores, alvo)
        desc = first_fit(sorted(valores, reverse=True), alvo)
        hc, h = encosta(valores, alvo, 0)
        sa, p = tempera(valores, alvo, 0, escolhido)
        ex = exato(valores, alvo)
        print('Instância', k, '| alvo', alvo)
        for nome, itens, iteracoes in [('FF', ff, len(valores)), ('FF decrescente', desc, len(valores)),
                                      ('HC', hc, h), ('SA', sa, p)]:
            print(nome, itens, 'soma', sum(itens), 'diferença', alvo-sum(itens), 'iterações', iteracoes)
        presas = sum(sum(encosta(valores, alvo, s)[0]) < sum(ex) for s in SEMENTES)
        print('Ótimo:', ex, '| HC abaixo do ótimo em', presas, 'de 30 execuções')


if __name__ == '__main__':
    executar()
import random
from pysat.solvers import Glucose3

# setar configuracao
LIMITE_MOVIMENTOS = 31 #supostamente 31 é o maximo de movimento antes de resolver

DIRECOES = {
    'C': (-1, 0),
    'B': (1, 0),
    'E': (0, -1),
    'D': (0, 1)
}
LINHAS = 3
COLUNAS = 3

# estado final 
ESTADO_FINAL = [
    [0, 1, 2],
    [3, 4, 5],
    [6, 7, 8]
]

# funcao para verificar se é sat
def testaSAT(tabuleiro):

    listaTabuleiro = [num for i in tabuleiro for num in i if num != 0]
    
    invercao = 0
    for i in range(len(listaTabuleiro)):
        for j in range(i + 1, len(listaTabuleiro)):
            if listaTabuleiro[i] > listaTabuleiro[j]:
                invercao += 1
    return invercao % 2 == 0

# criar um tabuleiro inicio sat
def criaInicioSAT():
    while True:
        valores = list(range(9))
        random.shuffle(valores)
        
        tabuleiro = []
        for linha in range(LINHAS):
            tabuleiro.append(valores[linha*COLUNAS : (linha+1)*COLUNAS])
            
        if testaSAT(tabuleiro):
            return tabuleiro


# funcao para criar as variáveis de posicao
def criar_variaveis(numMovimentos):
    variaveis = {}
    contador = 1
    
    # posicao 
    for tempo in range(1, numMovimentos + 2): 
        for linha in range(1, LINHAS + 1):
            for coluna in range(1, COLUNAS + 1):
                for valor in range(9):
                    nome_var = f"T{tempo}_POS{linha}_{coluna}_{valor}"
                    variaveis[nome_var] = contador
                    contador += 1
    
    # movimento
    for tempo in range(1, numMovimentos + 1):
        for direcao in DIRECOES.keys():
            nome_var = f"T{tempo}_MOV_{direcao}"
            variaveis[nome_var] = contador
            contador += 1
    
    return variaveis, contador


#adicionar ao glucose o inicio e o final
def solverInicio(solver, variaveis, tabuleiro):
    for l in range(LINHAS):
        for c in range(COLUNAS):
            valor = tabuleiro[l][c]
            clausula = f"T1_POS{l+1}_{c+1}_{valor}"
            solver.add_clause([variaveis[clausula]])

def solverFinal(solver, variaveis, numMovimentos):
    for l in range(LINHAS):
        for c in range(COLUNAS):
            valor = ESTADO_FINAL[l][c]
            clausula = f"T{numMovimentos+1}_POS{l+1}_{c+1}_{valor}"
            solver.add_clause([variaveis[clausula]])

# regras 
def regrasTransicao(solver, variaveis, numMovimentos):
    contador = 0
    for tempo in range(1, numMovimentos + 2):
        # cada posição so um valor
        for linha in range(1, LINHAS + 1):
            for coluna in range(1, COLUNAS + 1):
                # pelo menos um valor na posição
                umaClausula = [f"T{tempo}_POS{linha}_{coluna}_{valor}" for valor in range(9)]
                umLiteral = [variaveis[nome] for nome in umaClausula]
                solver.add_clause(umLiteral)
                contador += 1
                for v1 in range(9):
                    for v2 in range(v1 + 1, 9):
                        clausula = [f"-T{tempo}_POS{linha}_{coluna}_{v1}", f"-T{tempo}_POS{linha}_{coluna}_{v2}"]
                        literal = [-variaveis[f"T{tempo}_POS{linha}_{coluna}_{v1}"], -variaveis[f"T{tempo}_POS{linha}_{coluna}_{v2}"]]
                        solver.add_clause(literal)
                        contador += 1
        
        # cada valor nao se repete
        for valor in range(9):
            # pelo menos uma posição para valor
            umaClausula = [f"T{tempo}_POS{linha}_{coluna}_{valor}" for linha in range(1, LINHAS + 1) for coluna in range(1, COLUNAS + 1)]
            umLiteral = [variaveis[nome] for nome in umaClausula]
            solver.add_clause(umLiteral)
            contador += 1
            # no máximo uma posição para valor 
            posicoes = [(l, c) for l in range(1, LINHAS + 1) for c in range(1, COLUNAS + 1)]
            for idx1, (i1, j1) in enumerate(posicoes):
                for (i2, j2) in posicoes[idx1 + 1:]:
                    literal = [-variaveis[f"T{tempo}_POS{i1}_{j1}_{valor}"], -variaveis[f"T{tempo}_POS{i2}_{j2}_{valor}"]]
                    solver.add_clause(literal)
                    contador += 1
        
        # exatamente um movimento por tempo
        if tempo <= numMovimentos:
            movimentatempo = [f"T{tempo}_MOV_{direcao}" for direcao in DIRECOES.keys()]
            literaisMovimento = [variaveis[nome] for nome in movimentatempo]
            solver.add_clause(literaisMovimento) # pelo menos um movimento
            contador += 1
            for a in range(len(literaisMovimento)):
                for b in range(a + 1, len(literaisMovimento)):
                    literal = [-literaisMovimento[a], -literaisMovimento[b]]
                    solver.add_clause(literal)
                    contador += 1
    return contador

def regraMovimentos(solver, variaveis, numMovimentos):
    contador = 0

    for tempo in range(1, numMovimentos + 1): 
        # Para cada posição possível onde o 0 esta no tempo 'tempo'
        for l in range(1, LINHAS + 1):
            for c in range(1, COLUNAS + 1):
                for direcao, (dirLinha, dirColuna) in DIRECOES.items():
                    novalinha, novacoluna = l + dirLinha, c + dirColuna
                    if 1 <= novalinha <= LINHAS and 1 <= novacoluna <= COLUNAS:
                        # Regra 1: O espaço 0 se move.
                        var_P_t_l_c_0 = f"T{tempo}_POS{l}_{c}_0" 
                        var_A_t_direcao_nome = f"T{tempo}_MOV_{direcao}" 
                        var_P_tmais1_nl_nc_0 = f"T{tempo+1}_POS{novalinha}_{novacoluna}_0" 
                        
                        posicaoZero = [
                            -variaveis[var_P_t_l_c_0],              #posicao do 0
                            -variaveis[var_A_t_direcao_nome],       #direcao
                            variaveis[var_P_tmais1_nl_nc_0]         #nova posicao do 0
                        ]
                        solver.add_clause(posicaoZero)
                        contador += 1

                        # Regra 2: o que estava na nova posição do 0, vai pra onde o 0 estava
                        for valor in range(1, 9): 
                            var_P_t_nl_nc_valor = f"T{tempo}_POS{novalinha}_{novacoluna}_{valor}"
                            var_P_t_l_c_0 = f"T{tempo}_POS{l}_{c}_0"
                            var_A_t_direcao_nome = f"T{tempo}_MOV_{direcao}"
                            var_P_tmais1_la_ca_v = f"T{tempo+1}_POS{l}_{c}_{valor}"

                            outroValor = [
                                -variaveis[var_P_t_nl_nc_valor],    #posicao onde o numero tava
                                -variaveis[var_P_t_l_c_0],          #posicao do 0
                                -variaveis[var_A_t_direcao_nome],   #direcao
                                variaveis[var_P_tmais1_la_ca_v]     #posicao que o numero ficou
                            ]
                            solver.add_clause(outroValor)
                            contador += 1
                    
                    # quem não participa do movimento fica onde está
                    for linhak in range(1, LINHAS + 1):
                        for colunak in range(1, COLUNAS + 1):                            
                            vaiTrocar = False
                            if (linhak, colunak) == (l, c) or (linhak, colunak) == (novalinha, novacoluna):
                                vaiTrocar = True

                            if not vaiTrocar:
                                for valork in range(9):
                                    var_P_t_linhak_colunak_valork = f"T{tempo}_POS{linhak}_{colunak}_{valork}" 
                                    var_P_t_l_c_0 = f"T{tempo}_POS{l}_{c}_0" 
                                    var_A_t_direcao_nome = f"T{tempo}_MOV_{direcao}" 
                                    var_P_tmais1_linhak_colunak_valork = f"T{tempo+1}_POS{linhak}_{colunak}_{valork}" 


                                    naoTrocados = [
                                        -variaveis[var_P_t_linhak_colunak_valork],      #posicao do valor que nao vai movimentar
                                        -variaveis[var_P_t_l_c_0],                      #posicao do zero
                                        -variaveis[var_A_t_direcao_nome],               #direcao
                                        variaveis[var_P_tmais1_linhak_colunak_valork]   #continua no mesmo lugar
                                    ]
                                    solver.add_clause(naoTrocados)
                                    contador += 1
    return contador

# printa a solução do solver
def printarSolucao(modelo, variaveis, numMovimentos):
    tabuleiros_solucao = {}
    movimentos_solucao = {}
    
    # inverte o dicionario pra facilitar
    inv_variaveis = {v_id: clausula for clausula, v_id in variaveis.items()}

    for literal in modelo:
        
        if literal > 0: # Apenas literais positivos
            clausula = inv_variaveis.get(literal)
            
            if clausula is None:
                continue
            
            if clausula:
                if '_POS' in clausula:
                    partes = clausula.split('_')
                    tempo = int(partes[0][1:])
                    linha = int(partes[1][3:]) - 1
                    coluna = int(partes[2]) - 1
                    valor = int(partes[3])
                    
                    if tempo not in tabuleiros_solucao:
                        tabuleiros_solucao[tempo] = [[-1 for c in range(COLUNAS)] for l in range(LINHAS)]
                    tabuleiros_solucao[tempo][linha][coluna] = valor
                    
                elif '_MOV_' in clausula:
                    partes = clausula.split('_')
                    tempo = int(partes[0][1:])
                    direcao = partes[2]
                    movimentos_solucao[tempo] = direcao
    
    # Imprimir a sequência de tabuleiros
    print("\n--- Solução ---")
    for tempo in sorted(tabuleiros_solucao.keys()):
        print(f"\nTabuleiro no tempo {tempo}:\n")
        for linha in tabuleiros_solucao[tempo]:
            print(linha)
        
        if tempo in movimentos_solucao:
            print(f"\nMovimento no tempo {tempo}: {movimentos_solucao[tempo]}")
        print("\n","¨" * 25)

    # verifica se o estado final obtido é o esperado
    estadosolucao = tabuleiros_solucao.get(numMovimentos + 1)
    if estadosolucao == ESTADO_FINAL:
        print("\n👍 Estado final resolvido 👍")
    else:
        print("\n❌ Sem solucao")
        print("Estado final esperado:")
        for linha in ESTADO_FINAL:
            print(linha)
        print("Estado final obtido:")
        for linha in estadosolucao:
            print(linha)

# função principal para tentar resolver o puzzle
def resolvePuzzle(numMovimentos, tabuleiro_inicial):
    print(f"\n--- Tentando resolver com {numMovimentos} passos ---")
    
    variaveis, totalvariaveis = criar_variaveis(numMovimentos)
    solver = Glucose3()

    # adicionando as cláusulas ao solver
    solverInicio(solver, variaveis, tabuleiro_inicial)
    solverFinal(solver, variaveis, numMovimentos)
    regrasTransicao(solver, variaveis, numMovimentos)
    regraMovimentos(solver, variaveis, numMovimentos)
    #print(f"Total de cláusulas no solver: {solver.nof_clauses()}")

    if solver.solve():
        print(f"👍 Solucao encontrada com {numMovimentos} passos 👍")
        printarSolucao(solver.get_model(), variaveis, numMovimentos)
        return True
    else:
        print(f"❌ Sem solução com {numMovimentos} passos. ❌")
        return False

def executarcodigo():

    inicioTab = criaInicioSAT()
    print("Tabuleiro inicial criado ")
    for linha in inicioTab:
        print(linha)
    print(f"\nSAT? : {testaSAT(inicioTab)}")

    # tenta resolver aumentando o número de movimentos
    print(f"\nProcurando solução até {LIMITE_MOVIMENTOS} passos")
    achou = False
    for passos_tentativa in range(1, LIMITE_MOVIMENTOS + 1):
        if resolvePuzzle(passos_tentativa, inicioTab):
            achou = True
            break # para se achou solucao
    
    if not achou:
        print(f"\nNão achou solução em {LIMITE_MOVIMENTOS} passos.")

executarcodigo()
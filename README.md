# 🧩 8-Puzzle Solver com SAT (PySAT)

Este projeto implementa a resolução do problema clássico do **8-Puzzle** utilizando **lógica proposicional** e um **SAT Solver** (PySAT com Glucose3).

---

## 📌 Sobre o Problema

O **8-Puzzle** consiste em um tabuleiro 3x3 com números de 0 a 8, onde:

- O `0` representa o espaço vazio
- O objetivo é transformar um estado inicial em um estado final específico
- Movimentos permitidos: cima, baixo, esquerda, direita

### 🎯 Estado Final

[0, 1, 2]  
[3, 4, 5]  
[6, 7, 8]

---

## 🧠 Abordagem Utilizada

O problema é resolvido através de:

- Modelagem lógica do tabuleiro ao longo do tempo
- Codificação em CNF (Forma Normal Conjuntiva)
- Uso de SAT Solver

---

## ⚙️ Regras Modeladas

- Cada posição contém exatamente um valor
- Cada valor aparece uma única vez
- Apenas um movimento por tempo
- O espaço vazio (0) se move corretamente
- Troca com a peça adjacente
- Outras peças permanecem fixas

---

## 🚀 Como Executar

### Instalar dependências

pip install python-sat

### Executar

python nome_do_arquivo.py

---

## 🧪 Funcionamento

1. Gera um tabuleiro inicial válido
2. Verifica se é solucionável
3. Testa soluções com número crescente de movimentos
4. Exibe solução quando encontrada

---

## 🧩 Estrutura

- testaSAT
- criaInicioSAT
- criar_variaveis
- solverInicio
- solverFinal
- regrasTransicao
- regraMovimentos
- resolvePuzzle
- printarSolucao
- executarcodigo

---

## 📊 Observações

- Nem todo estado é solucionável
- Crescimento exponencial
- Limite atual: 31 movimentos

---

## 👨‍💻 Autor

Projeto acadêmico para estudo de SAT e lógica proposicional.

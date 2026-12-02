# Trabalho I — Estratégias de Busca Cega e Informada

**Curso:** Ciência de Dados e Inteligência Artificial  
**Disciplina:** 2COP015 — Inteligência Artificial  
**Universidade:** Universidade Estadual de Londrina (UEL)  
**Aluno:** Kauã Felipe Martins  
**Problema:** Otimização da quitação de múltiplas dívidas

## 1. Visão geral

O problema representa uma pessoa que precisa quitar várias dívidas dispondo de
um orçamento mensal fixo. Cada dívida possui saldo, taxa de juros mensal,
parcela mínima e multa por atraso. O objetivo é encontrar a sequência de
pagamentos que quite todas as dívidas com o menor custo acumulado de juros e
multas.

O problema é relevante porque duas estratégias financeiras comuns não são
necessariamente ótimas neste cenário:

1. **Avalanche:** priorizar a dívida com a maior taxa de juros.
2. **Bola de neve:** priorizar a dívida com o menor saldo.

Quando existem parcelas mínimas e multas, concentrar todo o pagamento na maior
taxa pode gerar multas nas demais dívidas. Por outro lado, pagar somente os
mínimos pode prolongar a incidência de juros. A busca considera todas as
alocações válidas de um orçamento mensal discretizado e encontra o plano de
menor custo.

## 2. Modelagem formal

Para `k` dívidas, cada estado é uma tupla com os saldos atuais:

```text
s = (b1, b2, ..., bk)
```

O estado inicial contém os saldos informados no JSON e o objetivo é:

```text
s_goal = (0, 0, ..., 0)
```

Em cada mês, uma ação é um vetor de pagamentos
`a = (a1, a2, ..., ak)` que respeita:

```text
0 <= ai <= bi
sum(ai) = min(orçamento mensal, saldo total restante)
```

Os pagamentos normalmente são gerados em múltiplos do campo `passo`, mas a
quitação exata de uma dívida também é permitida.

Para cada dívida ainda ativa, a transição calcula:

1. **Multa:** aplicada quando o pagamento é menor que a parcela mínima exigida;
2. **Saldo remanescente:** `bi - ai`;
3. **Juros:** `ceil(saldo remanescente * taxa)`;
4. **Novo saldo:** saldo remanescente + juros + multa.

O custo da transição é:

```text
c(s, a, s') = juros do mês + multas do mês
```

O principal das dívidas é fixo. Portanto, minimizar a soma dos custos das
transições equivale a minimizar o custo adicional de juros e multas até a
quitação.

## 3. Estratégias implementadas

### 3.1 Busca de Custo Uniforme (UCS)

A UCS é uma busca cega que prioriza o estado com menor custo acumulado
`g(n)`. Ela não utiliza conhecimento específico sobre as taxas ou sobre a
estrutura do problema. Como os custos das ações são diferentes, a UCS é mais
adequada que uma busca em largura, que minimizaria apenas a quantidade de
meses.

A UCS serve como referência de custo ótimo para avaliar o ganho da busca
informada.

### 3.2 A*

O A* prioriza os estados pela função:

```text
f(n) = g(n) + h(n)
```

onde:

- `g(n)` é o custo de juros e multas já acumulado;
- `h(n)` é uma estimativa do custo restante até a quitação;
- `f(n)` é a prioridade usada na fila.

### 3.3 Heurística Avalanche Relaxada

A heurística simula uma versão relaxada do problema:

- multas e parcelas mínimas são removidas;
- o orçamento é direcionado primeiro para as dívidas com maior taxa;
- as dívidas são processadas em ordem decrescente de juros.

Essa relaxação remove restrições e penalidades do problema real. Assim, o
custo estimado não supera o custo ótimo real, caracterizando uma heurística
admissível. A heurística orienta o A* para estados promissores sem alterar a
solução ótima encontrada.

## 4. Organização dos arquivos

- [`quitacao_dividas.py`](./quitacao_dividas.py): ponto de entrada, impressão
  sequencial e geração do relatório;
- [`modelos.py`](./modelos.py): classes `Debt`, `SearchResult` e
  `DebtPayoffProblem`;
- [`busca.py`](./busca.py): implementação da UCS e do A*;
- [`io_utils.py`](./io_utils.py): leitura do JSON, configuração de logs e
  impressão do plano;
- [`casos_testes.json`](./casos_testes.json): entrada dos casos;
- [`relatorio.txt`](./relatorio.txt): saída textual completa da última execução.

## 5. Como executar

É necessário Python 3.8 ou superior. O projeto usa somente a biblioteca
padrão do Python.

No terminal, entre na pasta `Dívidas` e execute:

```bash
python3 quitacao_dividas.py
```

No Windows, o comando equivalente normalmente é:

```bash
python quitacao_dividas.py
```

Durante o processamento, os resultados são exibidos sequencialmente no
console. A mesma saída é gravada imediatamente em
[`relatorio.txt`](./relatorio.txt), que é sobrescrito a cada execução.

Para cada caso e algoritmo, também é criado um log detalhado:

```text
log-ucs-<nome-do-caso>.txt
log-astar-<nome-do-caso>.txt
```

Os logs registram início e fim da busca, estados expandidos, ações geradas,
custos `g(n)`, heurísticas `h(n)`, prioridades `f(n)`, inserções na fronteira
e podas por custo.

## 6. Como alterar os testes pelo JSON

Os casos são definidos no arquivo
[`casos_testes.json`](./casos_testes.json). O objeto principal possui a chave
`casos`, que contém uma lista de problemas:

```json
{
  "casos": [
    {
      "nome": "Caso personalizado",
      "orcamento_mensal": 1000,
      "passo": 100,
      "dividas": [
        {
          "name": "Cartao",
          "initial_balance": 2000,
          "monthly_rate": 0.15,
          "min_payment": 200,
          "late_fee": 50
        }
      ]
    }
  ]
}
```

### Campos do caso

- `nome`: identificação exibida no relatório e usada no nome dos logs;
- `orcamento_mensal`: valor máximo disponível para pagamentos a cada mês;
- `passo`: granularidade dos pagamentos gerados;
- `dividas`: lista de dívidas do caso.

### Campos de cada dívida

- `name`: nome da dívida;
- `initial_balance`: saldo inicial inteiro;
- `monthly_rate`: taxa mensal em formato decimal (`0.15` representa 15%);
- `min_payment`: parcela mínima exigida;
- `late_fee`: multa fixa por não atingir a parcela mínima.

É possível adicionar, remover ou alterar casos sem modificar o código Python.
Depois de salvar o JSON, basta executar novamente o programa. Valores maiores,
mais dívidas ou passos menores aumentam a quantidade de estados e podem tornar
a UCS significativamente mais demorada.

## 7. Resultados obtidos

Os resultados abaixo foram observados no
[`relatorio.txt`](./relatorio.txt). Os tempos e o pico de memória dependem do
hardware e da execução, mas os custos e as contagens de estados representam
os casos avaliados.

| Caso | Estratégia | Custo | Meses | Expandidos | Gerados | Fronteira máxima | Tempo (ms) | Memória (KB) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Caso 1 | UCS | R$ 73 | 3 | 5 | 17 | 13 | 2,05 | 16,16 |
| Caso 1 | A* | R$ 73 | 3 | 4 | 13 | 10 | 1,44 | 7,76 |
| Caso 2 | UCS | R$ 455 | 5 | 136 | 1.940 | 1.796 | 259,78 | 1.203,09 |
| Caso 2 | A* | R$ 455 | 5 | 12 | 221 | 210 | 42,16 | 72,25 |
| Caso 3 | UCS | R$ 957 | 6 | 5.122 | 235.925 | 228.298 | 30.343,55 | 160.886,78 |
| Caso 3 | A* | R$ 957 | 6 | 74 | 3.175 | 3.086 | 454,53 | 1.846,89 |

As duas estratégias encontraram o mesmo custo ótimo em todos os casos:
R$ 73, R$ 455 e R$ 957. Isso confirma que o A* preservou a qualidade da
solução encontrada pela UCS.

## 8. Análise e conclusão

Os resultados demonstram a vantagem prática da busca informada. No caso
complexo, por exemplo, a UCS expandiu 5.122 estados e manteve uma fronteira
máxima de 228.298 estados, enquanto o A* expandiu apenas 74 estados e atingiu
uma fronteira máxima de 3.086 estados. O tempo caiu de aproximadamente
30,3 segundos para 0,45 segundo e o pico de memória foi reduzido de cerca de
160,9 MB para 1,8 MB.

Portanto, o A* foi **bem mais rápido e eficiente**, com custo computacional
menor, porque a heurística Avalanche Relaxada reduz a exploração de caminhos
pouco promissores. Ao mesmo tempo, ele manteve o mesmo custo financeiro ótimo
da UCS. O relatório detalha os planos mensais encontrados, enquanto os logs
permitem acompanhar tecnicamente a expansão da fronteira e a influência dos
valores heurísticos em cada busca.

> Obs.: O tempo e memória elevados se deram devido ao fato do código salvar logs e o relatório final em arquivos, porém, em testes nas quais não salvavam, observa-se o mesmo desempenho superior do A*.
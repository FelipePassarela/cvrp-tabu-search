# CVRP e Busca Tabu

[Voltar ao README](../README.md)

## Modelo de rotas

Uma solução $S$ atribui uma sequência de clientes a cada um dos $K$ veículos disponíveis. Denote o depósito por $D$, a demanda do cliente $i$ por $q_i$ e a capacidade comum por $Q$. Uma solução é viável quando cada cliente aparece exatamente uma vez no conjunto das sequências e, para toda rota $r$, vale

$$
\sum_{i \in r} q_i \le Q.
$$

Para calcular o custo de uma rota com $m$ clientes, acrescente o depósito nas duas extremidades, de modo que $v_0 = v_{m+1} = D$. A busca minimiza a soma dos custos das rotas.

$$
\min_S C(S) = \sum_{r \in S} C(r)
\qquad
C(r) = \sum_{j=0}^{m} d(v_j,v_{j+1})
$$

O [avaliador](../packages/core/src/cvrp_core/search/solution_evaluator.py) usa a métrica `EUC_2D`. Cada trecho é arredondado **antes** da soma. Um veículo sem clientes tem custo zero.

$$
d(i,j) = \left\lfloor \sqrt{(x_i-x_j)^2 + (y_i-y_j)^2} + 0{,}5 \right\rfloor
$$

O [material da disciplina](../references/CVRP.pdf) apresenta a formulação por arcos. A representação por sequências permite avaliar diretamente a ordem de visita usada pelo algoritmo.

## Formato das instâncias

As três aplicações usam o mesmo [leitor de arquivos `.vrp`](../packages/core/src/cvrp_core/search/instance_factory.py). Ao preparar uma instância própria, use [A-n33-k5.vrp](../benchmarks/general/A-n33-k5.vrp) como exemplo.

- O campo `NAME` deve terminar em `-kN`, em que `N` é o número de veículos. Em `A-n33-k5`, o sufixo indica cinco veículos. O leitor usa o nome declarado dentro do arquivo.
- `CAPACITY` define a capacidade de cada veículo. O único tipo de distância aceito é `EUC_2D`.
- `NODE_COORD_SECTION` e `DEMAND_SECTION` devem listar os mesmos identificadores. O depósito tem demanda zero e os clientes têm demandas positivas. Em `DEPOT_SECTION`, informe o identificador do único depósito seguido de `-1`.
- O leitor procura um inteiro positivo após `Optimal value:` no campo `COMMENT`. Sem essa referência, a busca ainda calcula as rotas, mas a calibração e o Time-to-Target não podem ser executados.

## Construção da solução inicial

O [First Fit Decreasing](../packages/core/src/cvrp_core/search/first_fit_solution_generator.py) ordena os clientes por demanda decrescente e desempata pelo menor identificador. Para cada cliente, percorre a frota na ordem original e acrescenta o cliente ao fim da primeira rota com capacidade suficiente.

Essa construção prioriza a distribuição da carga. A distância só entra no cálculo após a montagem das rotas. Se nenhum veículo puder receber o próximo cliente, a busca termina sem solução inicial. Essa falha da heurística não prova que a instância seja inviável.

## Seleção de um vizinho

A [vizinhança](../packages/core/src/cvrp_core/search/moves/neighbourhood.py) gera os movimentos na ordem da tabela. Cada movimento é aplicado a uma cópia da solução atual. A [seleção](../packages/core/src/cvrp_core/search/tabu/_candidate.py) compara os custos totais e mantém o primeiro vizinho admissível de menor custo em caso de empate.

| Movimento | Condições de geração | O que fica bloqueado após a escolha |
| --- | --- | --- |
| Inversão | Inverter um segmento contínuo de pelo menos dois clientes na mesma rota. | Outra inversão com o mesmo par de clientes nas extremidades, em qualquer ordem. |
| Realocação | Manter pelo menos um cliente na origem e testar todas as posições de inserção em outra rota com capacidade disponível. | O retorno do cliente ao veículo de origem. |
| Troca | Permutar um cliente de cada uma de duas rotas distintas, respeitando ambas as capacidades. | O retorno de cada cliente ao respectivo veículo de origem. |

Realocações e trocas compartilham as mesmas [chaves de retorno](../packages/core/src/cvrp_core/search/moves/tabu_keys.py). Por isso, uma troca pode impedir que uma realocação desfaça parte dela. Basta uma chave bloqueada para tornar o movimento tabu.

### Duração e aspiração

Após escolher um movimento na iteração $t$, a busca sorteia uma duração inteira $h$ com distribuição uniforme no intervalo inclusivo configurado. Limites iguais fixam a duração. A [memória](../packages/core/src/cvrp_core/search/tabu/memory.py) bloqueia as chaves nas próximas $h$ iterações, até $t+h$ inclusive. Com duração zero, a busca não registra o bloqueio.

Por exemplo, se a troca dos clientes 14 e 23 ocorrer na iteração 1 com duração 3, o retorno de 14 ao veículo 3 ou de 23 ao veículo 5 fica bloqueado nas iterações 2, 3 e 4. Na iteração 5, esse registro já expirou.

A **aspiração** admite um movimento tabu quando seu custo é estritamente menor que o melhor custo da execução. Se a solução atual custa 950 e a melhor custa 900, um vizinho tabu de custo 920 continua bloqueado. Um de custo 899 pode competir com os demais candidatos.

## Pseudocódigo

```text
atual ← First Fit Decreasing(instância)
se a construção falhou, retornar sem solução
melhor ← atual
memória ← vazia
iterações ← 0
sem_melhora ← 0

enquanto nenhum critério de parada for satisfeito:
    t ← iterações + 1
    remover da memória os bloqueios vencidos antes de t
    candidato ← vazio
    para cada movimento viável a partir de atual:
        vizinho ← aplicar movimento a uma cópia de atual
        se movimento é tabu e custo(vizinho) ≥ custo(melhor):
            continuar
        se candidato está vazio ou custo(vizinho) < custo(candidato.vizinho):
            candidato ← (movimento, vizinho)

    se candidato está vazio, encerrar o laço
    registrar os bloqueios do movimento escolhido pela duração sorteada
    atual ← candidato.vizinho
    iterações ← t
    se custo(atual) < custo(melhor):
        melhor ← atual
        sem_melhora ← 0
    senão:
        sem_melhora ← sem_melhora + 1

retornar melhor, custo(melhor), iterações
```

## Critérios de parada

O [laço da busca](../packages/core/src/cvrp_core/search/tabu/search.py) verifica os critérios após a construção inicial e ao fim de cada iteração. Basta satisfazer um deles. A ausência de movimento admissível também encerra a busca.

- **Busca e calibração** usam limites de iterações e de iterações consecutivas sem melhorar o melhor custo da execução. Recuperar parte de uma piora não zera o contador.
- **[Time-to-Target](../packages/ttt/src/cvrp_ttt/time_to_target_stop.py)** encerra a execução ao atingir o alvo ou esgotar o prazo. O relógio inclui a construção inicial. Como uma iteração pode terminar depois do prazo, o experimento só conta um acerto quando o melhor custo é menor ou igual ao alvo dentro do limite de tempo.

## Reprodução da primeira iteração

Após a [instalação](../README.md#-instalação), execute os dois comandos na raiz do repositório usando a instância padrão [A-n32-k5](../packages/search/src/cvrp_search/data/A-n32-k5.vrp).

```sh
uv run --locked --package cvrp-search cvrp-search --max-iterations 0 --seed 1
uv run --locked --package cvrp-search cvrp-search --max-iterations 1 --seed 1
```

| Rota | Solução inicial | Após a troca | Carga inicial → final |
| --- | --- | --- | --- |
| 3 | 18 → 17 → 8 → 10 → **14** → 29 | 18 → 17 → 8 → 10 → **23** → 29 | 100 → 88 |
| 5 | **23** → 15 → 30 → 19 | **14** → 15 → 30 → 19 | 10 → 22 |

O cliente 14 demanda 16 unidades e o cliente 23 demanda 4. A troca transfere 12 unidades de carga do veículo 3 para o 5. As outras três rotas permanecem iguais. O custo total passa de 2.344 para 2.184, uma economia de 160 unidades de distância.

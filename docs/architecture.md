# Arquitetura

[Voltar ao README](../README.md#-arquitetura) · [Algoritmo](algorithm.md)

As três aplicações chamam [`TabuSearch.solve`](../packages/core/src/cvrp_core/search/tabu/search.py) diretamente. O que muda entre elas é quem escolhe os parâmetros, quando a busca termina e qual resultado interessa ao usuário.

| Aplicação | O que varia | Quando parar | Resultado usado |
| --- | --- | --- | --- |
| Busca | Uma configuração escolhida pelo usuário | Limite de iterações ou estagnação | Melhor solução e custo |
| Calibração | Configuração a cada tentativa | Limites da configuração em teste | Gap relativo para comparar tentativas |
| Time-to-Target | Semente a cada execução | Alvo atingido ou prazo esgotado | Tempo e motivo do término de cada execução |

Em todos os casos, a falta de um movimento admissível também encerra a busca.

## Núcleo compartilhado

O módulo [`domain`](../packages/core/src/cvrp_core/domain/) representa clientes, depósito, rotas e veículos. O módulo [`search`](../packages/core/src/cvrp_core/search/) reúne a leitura de instâncias, a construção e avaliação de soluções e a exploração da vizinhança.

Cada chamada a `solve` cria seu próprio estado de busca, memória tabu e gerador de números aleatórios. Duas interfaces permitem adaptar a execução.

- [`StopCriterion`](../packages/core/src/cvrp_core/search/stop_criteria/stop_criterion.py) decide se a busca deve terminar. A configuração reúne um ou mais critérios e a duração tabu.
- [`SearchObserver`](../packages/core/src/cvrp_core/search/search_observer.py) recebe o progresso da solução inicial e de cada iteração concluída, antes da verificação dos critérios de parada. Assim, o Time-to-Target consegue registrar um acerto já na solução inicial.

Se a construção inicial falhar, `solve` retorna `None`. Caso contrário, devolve um `SearchResult` com a melhor solução, seu custo e o número de iterações concluídas.

## Busca pela linha de comando

A [CLI de busca](../packages/search/src/cvrp_search/cli.py) converte os argumentos em `TabuSearchConfig`, carrega a instância e executa a busca uma vez. O [módulo de saída](../packages/search/src/cvrp_search/output.py) recebe o resultado e o custo de referência para apresentar as rotas e calcular a diferença em relação ao ótimo conhecido.

## Calibração com Optuna

[`Calibration`](../packages/calibration/src/cvrp_calibration/calibration.py) fixa a instância, a semente e o custo de referência. Em seguida, entrega uma função de avaliação ao [`CalibrationOptimizer`](../packages/calibration/src/cvrp_calibration/calibration_optimizer.py). Essa divisão permite mudar a estratégia de otimização sem redefinir como uma configuração é avaliada.

1. [`OptunaCalibrationOptimizer`](../packages/calibration/src/cvrp_calibration/optuna/optimizer.py) cria um estudo e pede ao [`OptunaParamSampler`](../packages/calibration/src/cvrp_calibration/optuna/param_sampler.py) uma configuração para cada tentativa.
2. A função de avaliação executa a Busca Tabu com essa configuração e devolve o gap relativo.
3. O otimizador retorna a configuração de menor gap e o valor obtido. O campo `CalibrationResult.mean_gap` guarda o gap da tentativa vencedora em uma única instância e semente.

## Time-to-Target

O experimento acompanha o progresso em dois níveis.

- **Dentro de uma busca**, [`TimeToTargetRun`](../packages/ttt/src/cvrp_ttt/time_to_target_run.py) cria um critério de parada e um observador para a semente recebida. O [observador](../packages/ttt/src/cvrp_ttt/time_to_target_observer.py) preserva o melhor custo observado dentro do prazo, mesmo que a última iteração termine depois dele.
- **Entre buscas**, [`TimeToTargetExperiment`](../packages/ttt/src/cvrp_ttt/time_to_target_experiment.py) delega as sementes a um [executor sequencial ou paralelo](../packages/ttt/src/cvrp_ttt/execution/). A aplicação pode atualizar a barra de progresso na ordem de conclusão. O experimento ordena os resultados pela sequência de sementes antes de devolver `ExperimentResult`.

## Dependências e diagramas

A [raiz do workspace](../pyproject.toml) lista as três aplicações em `project.dependencies` e indica em `[tool.uv.sources]` que elas fazem parte do workspace. Cada aplicação declara sua dependência de `cvrp-core` no próprio `pyproject.toml`. Assim, `uv run` na raiz prepara as três CLIs e inclui o núcleo como dependência transitiva. A raiz permanece com `package = false` e os quatro pacotes compartilham o [`uv.lock`](../uv.lock).

O Import Linter verifica dois contratos. O núcleo não pode importar as aplicações, e nenhuma aplicação pode importar outra. Para verificar os contratos, execute `uv run lint-imports` na raiz.

| Modelo | Visualização | Fonte editável |
| --- | --- | --- |
| Busca Tabu e domínio do CVRP | [Abrir SVG](diagrams/tabu-search-domain-model.svg) | [PlantUML](diagrams/tabu-search-domain-model.puml) |
| Calibração e integração com Optuna | [Abrir SVG](diagrams/calibration-domain-model.svg) | [PlantUML](diagrams/calibration-domain-model.puml) |
| Time-to-Target e executores | [Abrir SVG](diagrams/ttt-domain-model.svg) | [PlantUML](diagrams/ttt-domain-model.puml) |

Para atualizar os SVGs após editar os modelos, execute o comando abaixo na raiz com Java, Graphviz e o arquivo `plantuml.jar` disponíveis. Ajuste o caminho do JAR conforme a instalação.

```sh
java -jar plantuml.jar -charset UTF-8 -nometadata -tsvg "docs/diagrams/*.puml"
```

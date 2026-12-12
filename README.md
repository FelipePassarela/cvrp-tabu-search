<div align="center">

# 🚚 CVRP Tabu Search

Busca Tabu para o Problema de Roteamento de Veículos Capacitados (CVRP)

[![Python 3.12 ou superior](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/-uv-DE5FE9?style=flat&logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/-Ruff-261230?style=flat&logo=ruff)](https://docs.astral.sh/ruff/)
[![ty](https://img.shields.io/badge/-ty-261230?style=flat)](https://docs.astral.sh/ty/)
[![Import Linter na main](https://github.com/FelipePassarela/cvrp-tabu-search/actions/workflows/import-linter.yml/badge.svg?branch=main)](https://github.com/FelipePassarela/cvrp-tabu-search/actions/workflows/import-linter.yml)

[Sobre o projeto](#-sobre-o-projeto) · [Instalação](#-instalação) · [Busca Tabu](#-busca-tabu) · [Calibração](#-calibração) · [Time-to-Target](#-time-to-target) · [Desenvolvimento](#-desenvolvimento) · [Distribuição](#-distribuição)

</div>

## 📖 Sobre o projeto

No CVRP, uma frota de veículos parte de um depósito para atender clientes com demandas conhecidas. O objetivo é minimizar a distância total percorrida. Cada cliente deve ser visitado uma única vez, e cada veículo deve retornar ao depósito sem exceder sua capacidade de carga.

Este projeto acadêmico implementa a Busca Tabu e oferece três comandos para investigar a qualidade das rotas e o tempo de busca.

| Pergunta | Comando | Resultado |
| --- | --- | --- |
| Quais rotas a busca encontrou? | [`cvrp-search`](#-busca-tabu) | Rotas, custo total e diferença em relação ao ótimo conhecido, quando disponível. |
| Quais parâmetros deram o menor gap percentual? | [`cvrp-calibration`](#-calibração) | Melhor configuração testada pelo Optuna para a instância e a semente escolhidas. |
| Quanto tempo a busca leva para atingir o ótimo conhecido? | [`cvrp-ttt`](#-time-to-target) | Gráfico dos tempos até o alvo e resultados de cada execução em JSON. |

Para uma primeira execução, siga as instruções de [instalação](#-instalação) e use a [instância incluída na CLI](packages/search/src/cvrp_search/data/). Há outras instâncias em [`benchmarks/general/`](benchmarks/general/) e [`benchmarks/selected/`](benchmarks/selected/). O [material de referência](references/) inclui o enunciado do trabalho e textos sobre CVRP e Busca Tabu.

## 🚀 Instalação

Na raiz do repositório, use o [uv](https://docs.astral.sh/uv/getting-started/installation/) para criar o ambiente com Python 3.12 e instalar os pacotes do workspace.

```sh
uv sync --locked --all-packages
```

## 🧠 Busca Tabu

```sh
uv run --locked --package cvrp-search cvrp-search --help
uv run --locked --package cvrp-search cvrp-search
uv run --locked --package cvrp-search cvrp-search benchmarks/general/A-n33-k5.vrp --seed 1
```

`cvrp-search` executa a busca tabu com inversões, realocações e trocas. Por padrão, usa a instância `A-n32-k5.vrp`, incluída no [pacote da CLI](packages/search/src/cvrp_search/data/). A primeira linha da saída reúne o melhor custo, o custo ótimo informado no arquivo `.vrp` e o gap absoluto e percentual. Sem valor de referência, o ótimo e o gap aparecem como `N/A`. Em seguida, a CLI mostra o total de iterações e os clientes de cada rota utilizada na ordem de visita. O depósito é implícito nas duas extremidades de cada rota.

Use `--max-iterations` e `--stagnation-limit` para ajustar os critérios de parada. Os padrões são 60 iterações e 30 iterações consecutivas sem melhora. Com `--max-iterations 0`, o comando exibe a solução inicial.

Use `--tabu-tenure-min` e `--tabu-tenure-max` para configurar o intervalo inclusivo de duração tabu, que por padrão vai de 1 a 15. Use valores iguais para fixar a duração ou dois zeros para desativar o bloqueio tabu. Use `--seed` para reproduzir os sorteios.

O comando `cvrp` continua disponível como alias. Também é possível executar a CLI com `uv run --locked --package cvrp-search python -m cvrp_search`.

## 🔧 Calibração

```sh
uv run --locked --package cvrp-calibration cvrp-calibration --help
uv run --locked --package cvrp-calibration cvrp-calibration benchmarks/general/A-n33-k5.vrp --seed 7 --trials 3 --max-iterations 10 20 --stagnation-limit 5 10 --tabu-tenure-min 1 4 --tabu-tenure-max 4 8
```

Informe uma instância `.vrp` com custo de referência, uma semente, o número de tentativas e as faixas dos hiperparâmetros. Cada faixa recebe dois limites inclusivos. Para fixar um hiperparâmetro, repita o mesmo valor nos dois limites.

O comando usa a mesma instância e semente em todas as tentativas. A saída mostra a configuração vencedora no formato de opções de `cvrp-search` e seu gap percentual. Também é possível usar `uv run --locked --package cvrp-calibration python -m cvrp_calibration` com os mesmos argumentos.

## 🎯 Time-to-Target

Use uma instância com custo ótimo conhecido. O comando abaixo executa três buscas com limite de 0,2 segundo por busca.

```sh
uv run --locked --package cvrp-ttt cvrp-ttt benchmarks/general/A-n33-k5.vrp --runs 3 --time-limit 0.2
```

A opção `--base-seed` é opcional. O padrão é `42`, então o exemplo usa as sementes `42`, `43` e `44`. Para sementes iniciais negativas, a sequência é decrescente. As opções `--tabu-tenure-min` e `--tabu-tenure-max` controlam a duração tabu em iterações, com valores padrão de 1 e 15.

O terminal mostra quantas buscas atingiram o alvo, esgotaram o tempo ou ficaram sem movimento admissível. O exemplo grava `results/ttt/A-n33-k5.json` e `results/ttt/A-n33-k5.png`. Use `--output-dir` para mudar o diretório e `--plot-format` para escolher entre `png`, `svg` e `pdf`. Se algum arquivo já existir, o comando só inicia o experimento com `--overwrite`.

Em terminais interativos, a barra avança a cada busca concluída e mostra o tempo decorrido, a estimativa de tempo restante e as contagens por resultado. A barra usa `stderr` e desaparece ao fim do experimento. Use `--no-progress` para ocultá-la e manter o resumo final em `stdout`.

Por padrão, `--workers 1` executa as buscas em sequência. Para executar até quatro buscas simultâneas em processos separados, use o comando abaixo.

```sh
uv run --locked --package cvrp-ttt cvrp-ttt benchmarks/general/B-n31-k5.vrp --runs 8 --time-limit 1 --workers 4
```

O campo `workers` na raiz do JSON registra o limite configurado. A barra avança conforme as buscas terminam e o JSON mantém a ordem das sementes. Cada busca tem seu próprio prazo, contado a partir da construção da solução inicial. A criação dos processos e a espera na fila ficam fora desse prazo.

Para comparar tempos até o alvo, mantenha o mesmo ambiente e número de workers. A disputa por CPU pode alterar o tempo de cada busca e o melhor custo observado até o prazo. Em buscas curtas, iniciar processos pode levar mais tempo do que a economia obtida com o paralelismo.

Consulte as opções com `uv run --locked --package cvrp-ttt cvrp-ttt --help`. Também é possível usar `uv run --locked --package cvrp-ttt python -m cvrp_ttt` com os mesmos argumentos.

### Gráfico pela API Python

O pacote `cvrp-ttt` gera o gráfico diretamente a partir de um experimento. Salve o exemplo em um arquivo Python na raiz do projeto e execute-o com `uv run --locked --package cvrp-ttt python exemplo.py`.

```python
from pathlib import Path

from cvrp_core.search.instance_factory import load_instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.experiment_config import ExperimentConfig
from cvrp_ttt.report.empirical_plot import export_plot
from cvrp_ttt.time_to_target_experiment import TimeToTargetExperiment

instance = load_instance("benchmarks/general/A-n33-k5.vrp")
config = ExperimentConfig(
    tenure=TabuTenure(1, 5), n_runs=10, base_seed=42, time_limit_seconds=5
)
result = TimeToTargetExperiment(config).run(instance)
export_plot(result, Path("A-n33-k5.png"))
```

O alvo é o ótimo conhecido. Cada ponto representa uma execução que atingiu o alvo dentro do prazo. Os tempos são ordenados do menor para o maior e o ponto de posição `i` recebe a probabilidade `(i - 0,5) / n`, seguindo [Aiex, Resende e Ribeiro](https://www.mauricio.resende.info/doc/tttplots.pdf#page=2).

Neste projeto, `n` inclui todas as tentativas. Execuções censuradas pelo prazo e as que ficaram sem movimentos admissíveis aparecem separadamente no rodapé e não geram pontos. O rodapé informa também a fração exata de acertos. Para obter uma figura vetorial, use a extensão `.svg` ou `.pdf`.

## 💻 Desenvolvimento

Os pacotes têm metadados próprios e compartilham o `uv.lock` da raiz.

- [`cvrp-core`](packages/core/) contém os modelos de domínio e as classes de busca, incluindo a representação de instâncias e soluções, os movimentos de vizinhança e a busca tabu.
- [`cvrp-search`](packages/search/) contém a CLI, que carrega a instância, executa a busca de `cvrp-core` e exibe o resultado.
- [`cvrp-calibration`](packages/calibration/) define o protocolo `CalibrationOptimizer` para a estratégia de otimização. O adaptador Optuna usa `OptunaParamSampler.sample(trial)` para converter cada trial em uma `TabuSearchConfig`. Use limites iguais nas faixas `IntDistribution` para manter um parâmetro fixo.
- [`cvrp-ttt`](packages/ttt/) é o pacote para experimentos de tempo até atingir o alvo (Time-to-Target).

Os testes de cada pacote ficam em `packages/<pacote>/tests/`.

Execute os testes com pytest. Use Ruff para lint e formatação e ty para checagem de tipos.

```sh
uv run --locked --all-packages pytest
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked --all-packages ty check
uv run --locked --all-packages lint-imports --no-cache
```

O Import Linter verifica que os pacotes de busca e calibração são independentes entre si e que ambos podem depender do core. O GitHub Actions roda essa checagem nas PRs e nos pushes para `main`.

Ative os hooks em cada clone. O Ruff verifica o lint e a formatação dos arquivos preparados para commit. O ty analisa o projeto inteiro quando há alterações em código Python ou na configuração do ambiente. O pytest executa a suíte completa antes de o Git gravar um commit de merge local automático.

```sh
uv run --locked pre-commit install
uv run --locked pre-commit run --all-files
uv run --locked pre-commit run --all-files --hook-stage pre-merge-commit
```

## 📦 Distribuição

Use `uv build --all-packages` para gerar os wheels e as distribuições de código-fonte em `dist/`.

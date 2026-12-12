<div align="center">

# 🚚 CVRP Tabu Search

Busca Tabu para o Problema de Roteamento de Veículos Capacitados (CVRP)

[![Python 3.12 ou superior](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/-uv-DE5FE9?style=flat&logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/-Ruff-261230?style=flat&logo=ruff)](https://docs.astral.sh/ruff/)
[![ty](https://img.shields.io/badge/-ty-261230?style=flat)](https://docs.astral.sh/ty/)
[![pytest na main](https://github.com/FelipePassarela/cvrp-tabu-search/actions/workflows/pytest.yml/badge.svg?branch=main)](https://github.com/FelipePassarela/cvrp-tabu-search/actions/workflows/pytest.yml)
[![Code Quality na main](https://github.com/FelipePassarela/cvrp-tabu-search/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/FelipePassarela/cvrp-tabu-search/actions/workflows/quality.yml)
[![Import Linter na main](https://github.com/FelipePassarela/cvrp-tabu-search/actions/workflows/import-linter.yml/badge.svg?branch=main)](https://github.com/FelipePassarela/cvrp-tabu-search/actions/workflows/import-linter.yml)

[Sobre o projeto](#-sobre-o-projeto) · [O problema](#-o-problema) · [Busca Tabu](#-busca-tabu) · [Arquitetura](#-arquitetura) · [Instalação](#-instalação) · [Execução](#-execução) · [Calibração](#-calibração) · [Time-to-Target](#-time-to-target) · [Desenvolvimento](#-desenvolvimento) · [Referências](#-referências) · [Autores](#-autores)

</div>

## 📖 Sobre o projeto

Desenvolvido para a [disciplina de Meta-heurísticas da UFES](references/Atividade-T2-2026-2.pdf), o projeto implementa a Busca Tabu em Python e oferece três comandos para investigar a qualidade das rotas e o tempo de busca.

| Pergunta | Comando | Resultado |
| --- | --- | --- |
| Quais rotas a busca encontrou? | [`cvrp-search`](#-execução) | Rotas, custo total e diferença em relação ao ótimo conhecido, quando disponível. |
| Quais parâmetros deram o menor gap percentual? | [`cvrp-calibration`](#-calibração) | Melhor configuração testada pelo Optuna para a instância e a semente escolhidas. |
| Quanto tempo a busca leva para atingir o ótimo conhecido? | [`cvrp-ttt`](#-time-to-target) | Gráfico dos tempos até o alvo e resultados de cada execução em JSON. |

Para uma primeira execução, siga as instruções de [instalação](#-instalação) e use a [instância incluída na CLI](packages/search/src/cvrp_search/data/). Há outras instâncias em [`benchmarks/general/`](benchmarks/general/) e [`benchmarks/selected/`](benchmarks/selected/). O [material de referência](references/) inclui o enunciado do trabalho e textos sobre CVRP e Busca Tabu.

## 🌐 O problema

No CVRP (*Capacitated Vehicle Routing Problem*), é preciso decidir **quais clientes cada veículo atende e em que ordem**. O objetivo é minimizar a distância total percorrida pela frota. Cada rota começa e termina no mesmo depósito, cada cliente recebe uma única visita e a soma das demandas de uma rota deve respeitar a capacidade do veículo.

Na [instância padrão A-n32-k5](packages/search/src/cvrp_search/data/A-n32-k5.vrp), cinco veículos de capacidade 100 atendem 31 clientes. O diagrama mostra duas das cinco rotas iniciais. Os números nos nós identificam os clientes.

```mermaid
flowchart LR
    D((Depósito)) -->|Rota 3| A[18] --> B[17] --> C[8] --> E[10] --> F[14] --> G[29] --> D
    D -->|Rota 5| H[23] --> I[15] --> J[30] --> K[19] --> D
```

## 🧠 Busca Tabu

A busca começa pelos clientes de maior demanda e coloca cada um no primeiro veículo com espaço suficiente (*First Fit Decreasing*). Em seguida, avalia três formas de modificar as rotas.

| Movimento | O que muda |
| --- | --- |
| Inversão | Inverte a ordem de um trecho de uma rota. |
| Realocação | Transfere um cliente para outra rota. |
| Troca | Permuta dois clientes de rotas diferentes. |

No exemplo acima, a primeira iteração **troca os clientes 14 e 23**. A carga da rota 3 cai de 100 para 88 e a da rota 5 sobe de 10 para 22. A distância total das cinco rotas diminui de **2.344 para 2.184**.

Para escapar de mínimos locais, a busca aceita o melhor movimento admissível mesmo quando ele aumenta o custo. A memória tabu restringe temporariamente o retorno a decisões recentes. O critério de aspiração permite ignorar um bloqueio se o movimento superar a melhor solução encontrada em toda a execução.

Consulte a [formulação do CVRP e o pseudocódigo da Busca Tabu](docs/algorithm.md) para reproduzir o exemplo e entender os critérios de parada.

## 🧩 Arquitetura

A [raiz do workspace](pyproject.toml) reúne as três aplicações. Elas compartilham a implementação da Busca Tabu em `cvrp-core`. As setas indicam as dependências diretas.

```mermaid
flowchart TD
    root["cvrp-tabu-search"] --> search["cvrp-search"]
    root --> calibration["cvrp-calibration"]
    root --> ttt["cvrp-ttt"]
    search --> core["cvrp-core"]
    calibration --> core
    ttt --> core
```

| Pacote | Responsabilidade |
| --- | --- |
| [`cvrp-core`](packages/core/) | Representa instâncias e rotas, avalia soluções e implementa a Busca Tabu. |
| [`cvrp-search`](packages/search/) | Executa uma busca e apresenta as rotas e o custo da melhor solução. |
| [`cvrp-calibration`](packages/calibration/) | Usa o Optuna para comparar configurações com a mesma instância e semente. |
| [`cvrp-ttt`](packages/ttt/) | Mede o tempo até o alvo em várias execuções e gera o relatório e o gráfico. |

O [guia de arquitetura](docs/architecture.md) mostra como cada aplicação configura a busca, acompanha o progresso e interpreta os resultados.

## 🚀 Instalação

Instale o [uv](https://docs.astral.sh/uv/getting-started/installation/) e execute os comandos na raiz do repositório. Você pode ir direto à [primeira busca](#-execução). O primeiro `uv run` cria a `.venv` e instala os quatro pacotes do workspace e suas dependências.

Para preparar o ambiente antes de abrir o projeto no editor, execute este comando opcional.

```sh
uv sync
```

Os pacotes exigem Python 3.12 ou superior. O [`.python-version`](.python-version) seleciona a versão 3.12 para desenvolvimento. Os exemplos foram testados com uv 0.8.18, a mesma versão usada no [GitHub Actions](.github/workflows/import-linter.yml).

## 🔎 Execução

Para a primeira busca, use a instância incluída no pacote e fixe a semente para reproduzir os sorteios da duração tabu.

```sh
uv run cvrp-search --seed 1
```

Com os demais parâmetros nos valores padrão, a busca em `A-n32-k5.vrp` produziu a seguinte saída.

```text
Best cost: 915 | Optimal cost: 784 | Gap: 131 (16.71%)
Completed iterations: 58
Route #1: 21 6 26 11 16 30 28
Route #2: 13 2 14 8 17 27
Route #3: 20 18 3 29 19 10 23
Route #4: 7 9 12 5 24 4 32 22 31
Route #5: 25 15
```

Cada linha de rota lista os clientes na ordem de visita. O veículo sai do depósito e volta a ele após o último cliente. O custo ficou 131 unidades acima do ótimo, um *gap* de 16,71%. Quando a instância não informa um custo de referência, a CLI exibe `N/A` para o ótimo e o gap.

| Argumento ou opção | Padrão | Uso |
| --- | --- | --- |
| `PATH` | `A-n32-k5.vrp` | Caminho para uma instância `.vrp` com distâncias `EUC_2D`. |
| `--seed` | Sem semente fixa | Reproduz os sorteios com uma semente inteira. |
| `--max-iterations` | `60` | Limita as iterações. Use `0` para ver a solução inicial. |
| `--stagnation-limit` | `30` | Limita as iterações consecutivas sem reduzir o menor custo encontrado. Mínimo de 1. |
| `--tabu-tenure-min` | `1` | Menor duração tabu em iterações. Aceita zero. |
| `--tabu-tenure-max` | `15` | Maior duração tabu, inclusive. Deve ser igual ou superior ao mínimo. |

Use limites iguais para fixar a duração tabu ou ambos em zero para desativar os bloqueios. Veja [como reproduzir a primeira iteração](docs/algorithm.md#reprodução-da-primeira-iteração).

Para escolher outra instância, passe o caminho do arquivo [`.vrp`](docs/algorithm.md#formato-das-instâncias) logo após o comando.

```sh
uv run cvrp-search benchmarks/general/A-n33-k5.vrp --seed 1
```

<details>
<summary>Ajuda e formas alternativas de execução</summary>

```sh
uv run cvrp-search --help
uv run cvrp-calibration --help
uv run cvrp-ttt --help
```

O comando `uv run cvrp` é um atalho para `uv run cvrp-search`. Também é possível executar os módulos com `uv run python -m cvrp_search`, `uv run python -m cvrp_calibration` ou `uv run python -m cvrp_ttt`.

Para instalar apenas as dependências de uma aplicação em um ambiente novo, consulte o [guia de desenvolvimento](docs/development.md#execução-seletiva).

</details>

## 🔧 Calibração

O Optuna compara configurações pelo gap percentual em uma instância com custo de referência. O exemplo testa três configurações com a semente 7.

```sh
uv run cvrp-calibration benchmarks/general/A-n33-k5.vrp --seed 7 --trials 3 --max-iterations 10 20 --stagnation-limit 5 10 --tabu-tenure-min 1 4 --tabu-tenure-max 4 8
```

A configuração vencedora obteve **21,18% de gap** nesse exemplo. O [guia de calibração](docs/calibration.md) explica as faixas de busca e mostra como reproduzir o resultado com `cvrp-search`.

## 🎯 Time-to-Target

Para medir o tempo até o ótimo conhecido, execute três buscas com prazo de 0,2 segundo **por busca**.

```sh
uv run cvrp-ttt benchmarks/general/A-n33-k5.vrp --runs 3 --time-limit 0.2 --output-dir results/exemplo-ttt
```

O comando grava `A-n33-k5.json` e `A-n33-k5.png` em `results/exemplo-ttt/`. O prazo curto serve para testar o fluxo e pode terminar sem acertos. Para repetir o teste, escolha outro diretório ou use `--overwrite` para substituir os arquivos.

Consulte o [guia de Time-to-Target](docs/time-to-target.md) para configurar o paralelismo, interpretar o gráfico e gerar figuras pela API Python.

## 💻 Desenvolvimento

Após a [instalação](#-instalação), execute as verificações na raiz do repositório.

```sh
uv run pytest
uv run ruff check
uv run ruff format --check
uv run ty check
uv run lint-imports
```

O [guia de desenvolvimento](docs/development.md) explica como testar um pacote, ativar os hooks do Git e gerar as distribuições dos quatro pacotes.

## 📚 Referências

- **CVRP** — [Problema de Roteamento de Veículos Capacitados](references/CVRP.pdf). Definição, formulação matemática e restrições do problema.
- **Busca Tabu** — Gendreau, M. *An Introduction to Tabu Search*. Em Glover, F. e Kochenberger, G. A. (orgs.). [Handbook of Metaheuristics](references/Handbook_of_Metaheuristics_2003.pdf), cap. 2. Kluwer Academic Publishers, 2003.
- **Instâncias** — [CVRPLIB](https://galgos.inf.puc-rio.br/cvrplib/index.php/en/instances). Conjuntos A e B de Augerat et al. e F de Fisher.
- **Time-to-Target** — Aiex, R. M., Resende, M. G. C. e Ribeiro, C. C. [TTT plots: a perl program to create time-to-target plots](https://link.springer.com/article/10.1007/s11590-006-0031-4). *Optimization Letters*, 1, 355–366, 2007.

Para uma introdução à Busca Tabu, consulte também os materiais de [André Gomes](references/Busca_Tabu.pdf) e de [Paulo E. G. Carvalho e João Vitor Camargo](references/BuscaTabu.pdf).

## 👥 Autores

[@FelipePassarela](https://github.com/FelipePassarela) · [@LuizFNolasco](https://github.com/LuizFNolasco) · [@tiagomacsantos](https://github.com/tiagomacsantos)

[Trabalho T2](references/Atividade-T2-2026-2.pdf) da disciplina de Meta-heurísticas, ministrada pela professora Maria Claudia Silva Boeres na Universidade Federal do Espírito Santo (UFES) em 2026/2.

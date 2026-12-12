# Time-to-Target

[Voltar ao README](../README.md#-time-to-target) · [Instalação](../README.md#-instalação)

O comando `cvrp-ttt` mede quanto tempo a Busca Tabu leva para atingir o ótimo informado na instância. Cada execução usa uma semente diferente e termina ao atingir o alvo, esgotar o prazo ou ficar sem movimento admissível.

## Primeiro experimento

```sh
uv run --locked --package cvrp-ttt cvrp-ttt benchmarks/general/A-n33-k5.vrp --runs 3 --time-limit 0.2 --output-dir results/exemplo-ttt
```

As sementes são 42, 43 e 44. No teste com prazo de 0,2 segundo por busca, o terminal mostrou o seguinte resumo.

```text
Target reached: 0/3 (0.00%)
Timeouts: 3
No admissible move: 0
```

Nesse caso, o gráfico fica sem pontos porque nenhuma execução atingiu o custo 661 dentro do prazo. O JSON ainda contém as três observações. O resultado pode variar com a máquina e a carga de trabalho.

## Opções

| Argumento ou opção | Padrão | Uso |
| --- | --- | --- |
| `PATH` | Obrigatório | Arquivo `.vrp` com ótimo conhecido. |
| `--runs` | Obrigatório | Número de buscas, no mínimo 1. |
| `--time-limit` | Obrigatório | Prazo positivo em segundos por busca. Use ponto como separador decimal. |
| `--base-seed` | `42` | Primeira semente. A sequência avança de um em um ou decresce se começar negativa. |
| `--workers` | `1` | Limite de buscas simultâneas. Com 1, as buscas são sequenciais. |
| `--tabu-tenure-min` | `1` | Duração tabu mínima em iterações, a partir de zero. |
| `--tabu-tenure-max` | `15` | Duração máxima inclusiva, igual ou superior à mínima. |
| `--output-dir` | `results/ttt` | Diretório para o JSON e a figura. |
| `--plot-format` | `png` | Formato da figura. Também aceita `svg` e `pdf`. |
| `--overwrite` | Desativado | Permite substituir arquivos existentes. |
| `--no-progress` | Desativado | Oculta a barra interativa e preserva o resumo final. |

## Ler os arquivos

O exemplo grava dois arquivos em `results/exemplo-ttt/`. Se algum deles já existir, a CLI interrompe o comando antes de iniciar as buscas. Para preservar o experimento anterior, escolha outro diretório com `--output-dir`.

- **`A-n33-k5.json`** registra a instância, a configuração, o limite de processos e a lista `runs` na ordem das sementes. Cada entrada contém `seed`, `elapsed_seconds`, `best_cost` e `status`. Se a própria construção inicial exceder o prazo, `best_cost` será `null`.
- **`A-n33-k5.png`** mostra a distribuição empírica dos tempos até o alvo. O rodapé resume também as buscas sem acerto.

| `status` | Interpretação |
| --- | --- |
| `target_reached` | A busca atingiu ou superou a qualidade do alvo dentro do prazo. |
| `timeout` | O prazo terminou sem acerto. |
| `no_admissible_move` | A busca ficou sem movimento admissível antes do prazo e sem atingir o alvo. |

## Execução paralela

```sh
uv run --locked --package cvrp-ttt cvrp-ttt benchmarks/general/B-n31-k5.vrp --runs 8 --time-limit 1 --workers 4 --output-dir results/exemplo-ttt
```

O exemplo distribui oito buscas entre até quatro processos. O prazo individual começa com a construção da solução inicial e exclui a criação dos processos e a espera na fila. Para comparar tempos, mantenha o mesmo ambiente e número de processos. A disputa por CPU pode afetar os tempos e os custos obtidos.

Em terminais interativos, a barra em `stderr` avança a cada conclusão e mostra o tempo decorrido, a estimativa de tempo restante e as contagens por resultado. Ela desaparece ao final. O resumo fica em `stdout`.

## Gráfico pela API Python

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
    tenure=TabuTenure(1, 5), n_runs=3, base_seed=42, time_limit_seconds=0.2
)
result = TimeToTargetExperiment(config).run(instance)
export_plot(result, Path("A-n33-k5.png"))
```

O alvo é o ótimo conhecido. Cada ponto representa uma execução que atingiu o alvo dentro do prazo. Os tempos são ordenados do menor para o maior e o ponto de posição `i` recebe a probabilidade `(i - 0,5) / n`, seguindo [Aiex, Resende e Ribeiro](https://www.mauricio.resende.info/doc/tttplots.pdf#page=2).

Neste projeto, `n` inclui todas as tentativas. Execuções censuradas pelo prazo e as que ficaram sem movimentos admissíveis aparecem separadamente no rodapé e não geram pontos. O rodapé informa também a fração exata de acertos. Para obter uma figura vetorial, use a extensão `.svg` ou `.pdf`.

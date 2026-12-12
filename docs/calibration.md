# Calibração com Optuna

[Voltar ao README](../README.md#-calibração) · [Instalação](../README.md#-instalação)

Use `cvrp-calibration` para escolher parâmetros da Busca Tabu em uma instância com custo de referência positivo. O Optuna minimiza o gap relativo $(C - C_{ref}) / C_{ref}$, em que $C$ é o melhor custo encontrado na tentativa. A CLI exibe o resultado em porcentagem.

## Definir o experimento

Execute na raiz do projeto. Todos os argumentos da tabela são obrigatórios.

```sh
uv run --locked --package cvrp-calibration cvrp-calibration benchmarks/general/A-n33-k5.vrp --seed 7 --trials 3 --max-iterations 10 20 --stagnation-limit 5 10 --tabu-tenure-min 1 4 --tabu-tenure-max 4 8
```

| Argumento ou opção | Exemplo | Significado |
| --- | --- | --- |
| `PATH` | `benchmarks/general/A-n33-k5.vrp` | Instância usada em todas as tentativas. |
| `--seed` | `7` | Semente para o Optuna e para cada execução da Busca Tabu. |
| `--trials` | `3` | Número de tentativas, no mínimo 1. |
| `--max-iterations` | `10 20` | Faixa do limite de iterações. Aceita zero. |
| `--stagnation-limit` | `5 10` | Faixa do limite de iterações sem melhora. Começa em 1 ou mais. |
| `--tabu-tenure-min` | `1 4` | Faixa do limite inferior da duração tabu. Aceita zero. |
| `--tabu-tenure-max` | `4 8` | Faixa do limite superior da duração tabu. Aceita zero. |

Cada faixa recebe dois inteiros em ordem crescente ou iguais, com ambos os extremos incluídos. Para manter o limite de iterações fixo em 60, por exemplo, use `--max-iterations 60 60`.

O Optuna escolhe os limites de duração para cada tentativa. A Busca Tabu usa esses limites para sortear a duração de cada bloqueio.

O segundo valor de `--tabu-tenure-min` deve ser menor ou igual ao segundo valor de `--tabu-tenure-max`. Se as faixas se sobrepõem, o amostrador exclui os máximos inferiores ao mínimo já escolhido.

## Reproduzir a configuração vencedora

Na execução do exemplo, a CLI imprimiu estas duas linhas ao final.

```text
Gap: 21.18%
Best configuration: --max-iterations 20 --stagnation-limit 8 --tabu-tenure-min 3 --tabu-tenure-max 4
```

Copie as opções de `Best configuration` para a busca e mantenha a instância e a semente originais. Cada opção agora recebe um único valor.

```sh
uv run --locked --package cvrp-search cvrp-search benchmarks/general/A-n33-k5.vrp --seed 7 --max-iterations 20 --stagnation-limit 8 --tabu-tenure-min 3 --tabu-tenure-max 4
```

```text
Best cost: 801 | Optimal cost: 661 | Gap: 140 (21.18%)
Completed iterations: 20
```

O gap de 21,18% corresponde à melhor das três tentativas nessa instância com a semente 7. Para avaliar se a configuração funciona bem em outros casos, repita a busca com outras sementes e instâncias.

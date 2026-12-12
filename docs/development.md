# Desenvolvimento

[Voltar ao README](../README.md#-desenvolvimento) · [Arquitetura](architecture.md)

Execute os comandos na raiz do repositório após a [instalação](../README.md#-instalação). Os quatro pacotes compartilham o ambiente do workspace e o [`uv.lock`](../uv.lock).

## Testes

Para executar a suíte completa, use `uv run --locked --all-packages pytest`. Para investigar uma mudança, restrinja o pytest ao diretório de testes do pacote.

| Pacote | Comando |
| --- | --- |
| [Núcleo](../packages/core/tests/) | `uv run --locked --all-packages pytest packages/core/tests` |
| [Busca](../packages/search/tests/) | `uv run --locked --all-packages pytest packages/search/tests` |
| [Calibração](../packages/calibration/tests/) | `uv run --locked --all-packages pytest packages/calibration/tests` |
| [Time-to-Target](../packages/ttt/tests/) | `uv run --locked --all-packages pytest packages/ttt/tests` |

Uma alteração na Busca Tabu pode afetar as três aplicações. Depois dos testes específicos do núcleo, execute a suíte completa para conferir essas integrações.

## Verificações de código

| Comando | O que verifica |
| --- | --- |
| `uv run --locked ruff check` | Regras de lint e ordenação dos imports. |
| `uv run --locked ruff format --check` | Formatação dos arquivos, sem modificá-los. |
| `uv run --locked --all-packages ty check` | Tipos nos quatro pacotes. |
| `uv run --locked --all-packages lint-imports --no-cache` | Independência entre aplicações e ausência de imports das aplicações pelo núcleo. |

Os contratos do Import Linter ficam no [`pyproject.toml` da raiz](../pyproject.toml). O [workflow do GitHub Actions](../.github/workflows/import-linter.yml) verifica esses contratos em pull requests e pushes para `main`.

## Hooks do Git

Para instalar os dois hooks definidos em [`.pre-commit-config.yaml`](../.pre-commit-config.yaml), execute uma vez por clone.

```sh
uv run --locked pre-commit install
```

- **Antes de um commit**, o Ruff verifica os arquivos Python e notebooks preparados para o commit. O ty verifica o projeto inteiro quando há mudanças em arquivos Python, de tipos ou de configuração do ambiente.
- **Antes de um commit de merge automático**, o pytest executa a suíte completa. Esse hook não é acionado em um avanço direto da branch (*fast-forward*).

Para executar as verificações dos dois estágios manualmente, use os comandos abaixo. A primeira linha considera todos os arquivos versionados elegíveis.

```sh
uv run --locked pre-commit run --all-files
uv run --locked pre-commit run --all-files --hook-stage pre-merge-commit
```

## Distribuição

Para gerar um wheel e uma distribuição de código-fonte de cada pacote em `dist/`, execute

```sh
uv build --all-packages
```

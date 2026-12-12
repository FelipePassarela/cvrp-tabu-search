# Desenvolvimento

[Voltar ao README](../README.md#-desenvolvimento) · [Arquitetura](architecture.md)

Execute os comandos na raiz do repositório após [instalar o uv](../README.md#-instalação). O primeiro `uv run` prepara o ambiente compartilhado pelos quatro pacotes. Use `uv sync` para sincronizar o ambiente sem iniciar um comando.

O uv usa as versões do [`uv.lock`](../uv.lock) e pode atualizar esse arquivo se as dependências declaradas mudarem. Para exigir que o arquivo já esteja atualizado, use `uv sync --locked` ou `uv run --locked pytest`. Os hooks e o CI usam `--locked` nas verificações.

## Execução seletiva

Em um ambiente novo, use `--package` para executar a busca sem instalar as dependências de calibração e de Time-to-Target.

```sh
uv run --package cvrp-search cvrp-search --seed 1
```

O primeiro `cvrp-search` seleciona o pacote e o segundo chama o executável. Para manter a seleção, repita a opção nas próximas execuções. Um `uv run` sem essa opção na raiz volta a preparar as três aplicações.

## Testes

Para executar a suíte completa, use `uv run pytest`. Para investigar uma mudança, restrinja o pytest ao diretório de testes do pacote.

| Pacote | Comando |
| --- | --- |
| [Núcleo](../packages/core/tests/) | `uv run pytest packages/core/tests` |
| [Busca](../packages/search/tests/) | `uv run pytest packages/search/tests` |
| [Calibração](../packages/calibration/tests/) | `uv run pytest packages/calibration/tests` |
| [Time-to-Target](../packages/ttt/tests/) | `uv run pytest packages/ttt/tests` |

Uma alteração na Busca Tabu pode afetar as três aplicações. Depois dos testes específicos do núcleo, execute a suíte completa para conferir essas integrações.

## Verificações de código

| Comando | O que verifica |
| --- | --- |
| `uv run ruff check` | Regras de lint e ordenação dos imports. |
| `uv run ruff format --check` | Formatação dos arquivos, sem modificá-los. |
| `uv run ty check` | Tipos nos quatro pacotes. |
| `uv run lint-imports` | Independência entre aplicações e ausência de imports das aplicações pelo núcleo. |

Em pull requests e pushes para `main`, o GitHub Actions executa três workflows independentes.

- [pytest](../.github/workflows/pytest.yml) executa a suíte completa.
- [Code Quality](../.github/workflows/quality.yml) verifica lint, formatação e tipos em etapas separadas com Ruff e ty.
- [Import Linter](../.github/workflows/import-linter.yml) verifica os contratos definidos no [`pyproject.toml` da raiz](../pyproject.toml).

## Hooks do Git

Para instalar os dois hooks definidos em [`.pre-commit-config.yaml`](../.pre-commit-config.yaml), execute uma vez por clone.

```sh
uv run pre-commit install
```

- **Antes de um commit**, o Ruff verifica os arquivos Python e notebooks preparados para o commit. O ty verifica o projeto inteiro quando há mudanças em arquivos Python, de tipos ou de configuração do ambiente.
- **Antes de um commit de merge automático**, o pytest executa a suíte completa. Esse hook não é acionado em um avanço direto da branch (*fast-forward*).

Para executar as verificações dos dois estágios manualmente, use os comandos abaixo. A primeira linha considera todos os arquivos versionados elegíveis.

```sh
uv run pre-commit run --all-files
uv run pre-commit run --all-files --hook-stage pre-merge-commit
```

## Distribuição

Para gerar um wheel e uma distribuição de código-fonte de cada pacote em `dist/`, execute

```sh
uv build --all-packages
```

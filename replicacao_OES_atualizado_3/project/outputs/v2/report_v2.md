# Relatório v2 — Pré-processamento melhorado (comparação com a replicação fiel)

Esta variante mantém **a mesma arquitetura** (pool da Tabela 3 → SES-GA com
fitness de acurácia+diversidade → DES → OES → 5 métricas → Wilcoxon) e muda
**apenas o pré-processamento**, para isolar o efeito dos dados. Todas as
métricas seguem calculadas no **esforço bruto** (o alvo é log-transformado só
para o treino e revertido na avaliação), então os números são comparáveis com a
execução anterior (colunas `v1`).

## O que mudou no pré-processamento (3 melhorias)

1. **Alvo em log1p (+MinMax)** nas duas bases — corrige a forte assimetria
   (skew 3.7/3.3 → ~0). Treina-se no espaço log; as métricas são revertidas
   para o esforço bruto.
2. **Remoção direcionada de atributos** (além do recorte da replicação):
   - Finnish (removidos a mais): `AllFP_ep20` (agregado = soma das componentes,
     VIF = ∞), `IntFP`, `AlgFP` (variância quase-nula) → conjunto final:
     28 features (incl. alvo).
   - Maxwell (removidos a mais): `Har`, `T01`, `T04`, `T06`, `T13` (informação
     mútua ≈ 0) → conjunto final: 16 features
     (incl. alvo).
3. **Split 70:30 estratificado por quantis do alvo** (em vez de aleatório puro)
   + **validação cruzada repetida** (10 splits) para estimativas estáveis.

> Não foram aplicados **PCA** nem **resampling de regressão**: o diagnóstico
> mostrou baixa compressibilidade (95% da variância exige 23/30 e 16/20
> componentes), tornando-os de baixo valor aqui. Podem ser adicionados se
> desejado.

## Tabela 4 — Finnish: ensembles v2 × v1 × artigo

| Modelo | sMAPE v2 | sMAPE v1 | Δ | art |
|---|---|---|---|---|
| SES | 51.1074 | 66.2869 | -15.1795 | 27.825 |
| DES | 50.8132 | 61.9997 | -11.1865 | 33.884 |
| OES | 50.1603 | 64.1734 | -14.0131 | 23.896 |

(Comparação completa de todos os modelos em `outputs/v2/tables/tabela4_finnish_v2.csv`.)

## Tabela 5 — Maxwell: ensembles v2 × v1 × artigo

| Modelo | sMAPE v2 | sMAPE v1 | Δ | art |
|---|---|---|---|---|
| SES | 48.5092 | 76.3563 | -27.8471 | 23.527 |
| DES | 50.6051 | 79.3708 | -28.7657 | 16.558 |
| OES | 48.9784 | 72.0658 | -23.0874 | 15.057 |

(Comparação completa em `outputs/v2/tables/tabela5_maxwell_v2.csv`.)

## Tabela 6 — Wilcoxon (p-value): v2 × v1

| Modelo | Finnish v2 | Finnish v1 | Maxwell v2 | Maxwell v1 |
|---|---|---|---|---|
| Static Ensemble Selection (SES) | 0.0187 | 0.766 | 0.7381 | 0.2935 |
| Dynamic Ensemble Selection (DES) | 0.0656 | 0.9542 | 0.953 | 0.4413 |
| Omni Ensemble Selection (OES) | 0.0275 | 0.8651 | 0.768 | 0.3736 |
| OES ponderado por competencia (DW) | 0.025 | 0.8832 | 0.768 | 0.3525 |

## Robustez — validação cruzada repetida (10 splits estratificados)

Média ± desvio-padrão das métricas dos 3 ensembles (esforço bruto). O desvio
indica o quanto o resultado de um único holdout é confiável — relevante
sobretudo no Maxwell (teste ~19 pontos).

| Dataset | Ensemble | sMAPE (média±dp) |
|---|---|---|
| Finnish | SES | 56.488 ± 3.2728 |
| Finnish | DES | 56.7029 ± 3.8464 |
| Finnish | OES | 55.818 ± 3.0747 |
| Finnish | OES-pond | 56.2299 ± 3.1949 |
| Maxwell | SES | 52.0482 ± 5.274 |
| Maxwell | DES | 53.3166 ± 6.715 |
| Maxwell | OES | 49.6063 ± 5.6894 |
| Maxwell | OES-pond | 50.879 ± 5.602 |

## Como ler a comparação

- **sMAPE**: menor é melhor.
- A coluna **Δ** é (v2 − v1) no esforço bruto. Δ negativo em sMAPE indica
  **melhora** com o pré-processamento.
- A coluna **art** repete o valor do artigo (referência), lembrando que a
  igualdade decimal não é esperada (features exatas e hiperparâmetros do GA/DES
  não constam do artigo).

Arquivos: tabelas em `outputs/v2/tables/`, figuras em `outputs/v2/figures/`.

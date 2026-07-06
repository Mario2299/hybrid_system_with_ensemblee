# Replicação — Omni-Ensemble Selection (OES) / Software Effort Estimation

Replicação do experimento de Jadhav et al., *"Effective Software Effort
Estimation Leveraging Machine Learning for Digital Transformation"* (IEEE Access,
vol. 11, 2023), com duas simplificações de projeto: **pool de 5 modelos
individuais** (SVM, MLP, kNN, LR, NB — os aprendizes de tipo ensemble do artigo
foram removidos), seleção **SES-GA → DES → OES → OES-ponderado (DW)** e **uma única métrica, o sMAPE**.
Figuras 4/5 (scatter).

## Como executar

Há duas formas equivalentes (mesma lógica em `src/pipeline.py`, sem duplicação):

**1. Notebooks (recomendado, fase a fase):**
```bash
pip install -r requirements.txt
jupyter notebook notebooks/01_replicacao_OES.ipynb   # ARTIGO: Finnish + Maxwell (replicação fiel)
jupyter notebook notebooks/02_multibase_OES.ipynb    # MULTI: 6 bases de SEE (4 novas + Finnish + Maxwell)
```

**2. Linha de comando (gera tudo de uma vez):**
```bash
pip install -r requirements.txt
python src/run_experiment.py
```

Ambos produzem os mesmos artefatos em `outputs/`. Sementes fixas
(`random_state = 42`) garantem reprodutibilidade.

## Estrutura

```
data/raw/            Finnish407.csv, maxwell.arff (artigo) +
                     desharnais.csv, china.arff, kitchenham.arff, coc81-dem.arff (multi-base)
notebooks/
  01_replicacao_OES.ipynb   ARTIGO: Finnish, depois Maxwell (replicação fiel, por fase)
  02_multibase_OES.ipynb    MULTI: 6 bases de SEE (4 novas + Finnish + Maxwell)
src/
  data_prep.py       Fase 1: carga, ausentes, checagem Tabela 2, seleção 31/21, MinMax, split 70:30
  models.py          Pool de 5 modelos individuais (SVM, MLP, kNN, LR, NB). NB adaptado p/ regressão; classe XGBoost própria mantida, porém fora do pool
  ensembles.py       Fase 2/3: SES-GA, DES (implementado na mão), OES
  metrics.py         sMAPE (Eq. 2) — métrica única do projeto
  tabelas.py         Valores-alvo do artigo + montagem das tabelas (obtido×artigo×Δ)
  figures.py         Figuras 4/5 (scatter real × previsto)
  pipeline.py        Funções por fase (fonte única, usada pelos notebooks e CLIs)
  report.py          Gera outputs/report.md
  run_experiment.py  Ponto de entrada por linha de comando (artigo)
  data_prep_v2.py / run_experiment_v2.py   Variante de pré-processamento melhorado (artigo)
  diagnostico_preproc.py   Diagnóstico de pré-processamento (artigo)
  data_multi.py            Carga generalizada multi-base (baseline + melhorado por regras)
  run_experiment_multi.py  Roda o pipeline nas 6 bases (holdout + robustez)
outputs/
  tables/            tabela4_finnish.csv, tabela5_maxwell.csv, tabela6_wilcoxon.csv
  figures/           fig4, fig5 (.png)
  report.md          Relatório: checagens, tabelas comparadas, pressupostos, discussão
  v2/                Variante melhorada do artigo (tabelas, figuras, report_v2.md)
  multi/             Experimento multi-base (tables/, figures/, report_multi.md)
```

## Diagnóstico e variante de pré-processamento melhorado (v2)

Além da replicação fiel, há dois extras (que **não** alteram a replicação):

- **Diagnóstico de pré-processamento:** `python src/diagnostico_preproc.py`
  gera `outputs/diagnostico_preprocessamento.md` + figuras em
  `outputs/figures/diagnostico/` (assimetria do alvo, variância quase-nula,
  redundância/VIF, informação mútua, PCA, outliers).
- **Variante melhorada (v2):** `python src/run_experiment_v2.py` mantém a mesma
  arquitetura (pool → SES-GA → DES → OES) e muda só o pré-processamento
  (log1p no alvo; remoção direcionada de atributos; split estratificado + CV
  repetida). Gera `outputs/v2/` com tabelas comparando **v2 × v1 × artigo** e
  uma tabela de **robustez** (média ± dp em validação cruzada repetida). Use
  `data_prep_v2.py` em conjunto com `pipeline.py` (mesmas fases da replicação).

## Experimento multi-base (8 bases: 6 de SEE + 2 de contraste)

`python src/run_experiment_multi.py` aplica **o mesmo pipeline** (pool → SES-GA →
DES → OES → OES-ponderado (DW) → sMAPE → Wilcoxon) às 8 bases (6 de SEE + 2 de
regressão genérica, como contraste), em dois modos de pré-processamento
(`baseline` = limpeza mínima; `melhorado` = regras automáticas: remove
variância≈0, correlação>0.98 e informação-mútua≈0, aplica `log1p` no alvo
assimétrico e split estratificado). Inclui um **teste pareado método×método**
(Wilcoxon nos erros absolutos) que, ao rejeitar H0, indica **quem vence** (não só
"rejeita"). Acrescente `robustez` para a validação cruzada repetida:

```bash
python src/run_experiment_multi.py                       # holdout + figuras + ranking + significância + report
python src/run_experiment_multi.py robustez              # robustez (CV repetida) das 8 bases
python src/run_experiment_multi.py robustez debutanizer,abalone   # só as bases grandes (cap=700)
python src/run_experiment_multi.py report_robustez       # (re)escreve a seção de robustez no report
```

Gera `outputs/multi/` (tabelas comparativas por base, `oes_ranking.csv`,
`significancia_pareada.csv`, `robustez_oes.csv`, scatters e `report_multi.md`).
O notebook `02_multibase_OES.ipynb` cobre o mesmo experimento.

**Bases, categoria e procedência (sem duplicatas):**
- **SEE (esforço de software):** Finnish e Maxwell (artigo); **Desharnais**
  (J.M. Desharnais, 1989; 81 proj. canadenses; PROMISE); **China** (499 proj.
  por pontos de função; PROMISE/ISBSG); **Kitchenham** (Kitchenham, Pfleeger,
  McColl & Eagan, 2002; PROMISE); **COCOMO81** (B. Boehm, *Software Engineering
  Economics*, 1981; 63 proj.; PROMISE).
- **Regressão genérica (não-SEE), incluídas a pedido como contraste:**
  `phpWT77lf.arff` = **debutanizer** (sensor virtual de processo químico;
  Fortuna et al., 2007; OpenML) e **abalone** (idade de moluscos; UCI, Nash et
  al., 1994). Nelas os 3 métodos atingem sMAPE baixo (~15–28%), evidenciando que
  o sMAPE alto em SEE é intrínseco à dificuldade do problema, não do método.

Colunas de **vazamento** (derivadas do esforço ou só conhecidas ao fim) são
removidas nos dois modos: China `PDR_*`/`NPD*`/`N_effort`; `Duration`/`Length`/
`Time`/`Actual.duration`; COCOMO `months`/`defects`; além de IDs, datas e strings.

## Observações importantes

- **Datasets validados contra a Tabela 2** (Finnish 405 obs. após remover as 2
  linhas com Worksup=0; Maxwell 62 obs.) — ver `outputs/report.md`.
- **Implementação própria (não é "só sklearn")**: todo o mecanismo de ensemble
  é código próprio — o **SES-GA**, o cálculo de **diversidade** e a **DES**
  (competência local por vizinhos). Os regressores-base vêm de bibliotecas.
- A classe **`models.XGBoostRegressor`** (gradient boosting regularizado escrito
  do zero) foi mantida no código, mas está **fora do pool** reduzido.
- **Decisões onde o artigo é omisso** (seleção exata de features, hiperparâmetros
  do GA, neurônios do MLP, kernel/k de SVM/kNN, etc.) estão na seção
  **"Pressupostos"** do `outputs/report.md`.
- Os **valores decimais exatos das Tabelas 4–6 não são reproduzíveis** dadas as
  ambiguidades do artigo; o relatório traz obtido × artigo × delta.

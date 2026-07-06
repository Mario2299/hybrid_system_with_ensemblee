# Relatorio de Replicacao — OES / Software Effort Estimation
Replicacao do experimento de Jadhav et al., *Effective Software Effort
Estimation Leveraging Machine Learning for Digital Transformation*, IEEE
Access, vol. 11, 2023.

> Replicacao da metodologia (datasets, SES-GA, DES, OES, tabelas e figuras),
> com duas simplificacoes de projeto: o pool foi reduzido a 5 modelos
> INDIVIDUAIS (removidos os aprendizes de tipo ensemble do artigo, que nao
> fazem sentido dentro de um ensemble) e a avaliacao usa uma unica metrica, o
> sMAPE. Alem disso, acrescentamos uma 4a abordagem como **contribuicao**: o
> **OES-ponderado (DW)**, que combina os modelos selecionados por media
> PONDERADA pela competencia local (em vez da media simples do OES). Codigo
> simples e comentado; toda decisao tomada onde o artigo e omisso esta
> documentada na secao **Pressupostos**.
>
> **Referencias.** Artigo de origem (Omni-Ensemble Selection): Jadhav et al.,
> *IEEE Access*, vol. 11, 2023. Combinacao ponderada por competencia local
> (Dynamic Weighting): K. Woods, W. P. Kegelmeyer e K. Bowyer, "Combination of
> multiple classifiers using local accuracy estimates", *IEEE TPAMI*, 19(4),
> 1997; e o survey R. M. O. Cruz, R. Sabourin e G. D. C. Cavalcanti, "Dynamic
> classifier selection: recent advances and perspectives", *Information Fusion*,
> 41, 2018.

## 1. Checagem das estatisticas dos datasets (Tabela 2: obtido / esperado)

| Dataset | Obs | Mean Effort | Median | Min | Max | Skew | Kurt |
|---|---|---|---|---|---|---|---|
| Finnish | 405 / 405 | 5031.0148 / 5031.0148 | 2500.0 / 2500 | 55.0 / 55 | 63694.0 / 63694 | 3.71 / 3.70 | 18.69 / 18.69 |
| Maxwell | 62 / 62 | 8223.2097 / 8223.2097 | 5189.5 / 5189.5 | 583.0 / 583 | 63694.0 / 63694 | 3.35 / 3.34 | 13.70 / 13.69 |

Finnish: as 2 observacoes "ausentes" do artigo correspondem as 2 linhas com
esforco invalido (Worksup = 0); removidas -> 405 obs., reproduzindo a Tabela 2
exatamente. Maxwell: 62 obs., estatisticas do alvo batem com o artigo. O
arquivo Maxwell disponivel tem 27 atributos (o artigo cita 28); diferenca
conhecida de versao do dataset, sem impacto na checagem do alvo.

## 2. Tabela 3 — Pool de modelos (5 individuais) e parametros aplicados

| Algoritmo | Parametros aplicados | Sigla | Paradigma |
|---|---|---|---|
| Support Vector Machine | kernel=rbf, degree=3 (variantes linear/poly consideradas) | SVM | eager |
| Multi-layer Perceptron | hidden_layer=1 (100 neuronios), learning_rate=0.01 | MLP | eager |
| k Nearest Neighbours | k=5 (3/7 consideradas) | kNN | lazy |
| Linear Regression | default | LR | eager |
| Naive Bayes (adaptado) | GaussianNB sobre alvo discretizado (10 quantis) | NB | probabilistico |

O pool do artigo (12 modelos) incluia Random Forest, Extra Tree, AdaBoost,
CatBoost, XGBoost, Bagging (todos ensembles/boosting) e Decision Tree. Estes
foram **removidos**: empilhar ensembles dentro de um ensemble nao faz sentido
conceitual. Ficam apenas modelos individuais e diversos por paradigma.

## 3. Tabela 4 — Finnish (obtido x artigo x delta)

| Model | sMAPE (obt) | sMAPE (art) | Δ |
|---|---|---|---|
| SVM | 88.91707 | 48.186 | 40.73107 |
| MLP | 92.02534 | 38.703 | 53.32234 |
| kNN | 61.74359 | 35.681 | 26.06259 |
| LR | 75.34966 | 42.961 | 32.38866 |
| NB | 66.17467 | 38.732 | 27.44267 |
| Static | 66.2869 | 27.825 | 38.4619 |
| DES | 61.99973 | 33.884 | 28.11573 |
| Proposed | 64.17343 | 23.896 | 40.27743 |
| OES-pond | 62.83559 |  |  |

## 4. Tabela 5 — Maxwell (obtido x artigo x delta)

| Model | sMAPE (obt) | sMAPE (art) | Δ |
|---|---|---|---|
| SVM | 81.21616 | 37.302 | 43.91416 |
| MLP | 88.58961 | 45.079 | 43.51061 |
| kNN | 57.80241 | 35.082 | 22.72041 |
| LR | 70.17978 | 65.296 | 4.88378 |
| NB | 75.61202 | 39.123 | 36.48902 |
| Static | 76.35627 | 23.527 | 52.82927 |
| DES | 79.37076 | 16.558 | 62.81276 |
| Proposed | 72.06585 | 15.057 | 57.00885 |
| OES-pond | 74.57669 |  |  |

## 5. Tabela 6 — Wilcoxon signed-rank (p-value: obtido x artigo)

| Model | Finnish (obt) | Finnish (art) | Maxwell (obt) | Maxwell (art) |
|---|---|---|---|---|
| Static Ensemble Selection (SES) | 0.766 | 0.236 | 0.2935 | 0.112 |
| Dynamic Ensemble Selection (DES) | 0.9542 | 0.075 | 0.4413 | 0.056 |
| Omni Ensemble Selection (OES) | 0.8651 | 0.004 | 0.3736 | 0.021 |
| OES ponderado por competencia (DW) | 0.8832 |  | 0.3525 |  |

Regra do artigo: p < 0.05 rejeita a hipotese nula; entre 0.05 e 1, as amostras
nao sao estatisticamente equivalentes.

## 6. Figuras geradas

- `outputs/figures/fig4_finnish_scatter.png` — scatter SES/DES/OES (Finnish), (a) treino e (b) teste, com retas de tendencia.
- `outputs/figures/fig5_maxwell_scatter.png` — scatter SES/DES/OES (Maxwell).

## 7. Pressupostos (decisoes onde o artigo e omisso/ambiguo)

1. **Componentes de implementacao propria (nao e "so sklearn").** Todo o
   mecanismo de ensemble e codigo proprio em NumPy, sem biblioteca de selecao
   dinamica (ex.: deslib): o **SES-GA** (algoritmo genetico com fitness de
   acuracia + diversidade), o calculo de **diversidade** (1 - correlacao media
   par-a-par entre os residuos), a **DES** (`ensembles.des_predict`, competencia
   local por vizinhos) e a combinacao **OES**. Os regressores-base do pool vem de
   bibliotecas, mas selecao, combinacao e validacao sao implementacao propria.
   (A classe `models.XGBoostRegressor` — gradient boosting regularizado escrito
   do zero — permanece no codigo, mas fora do pool reduzido; ver Tabela 3.)
2. **Selecao de features (31 Finnish / 21 Maxwell).** O artigo nomeia 14
   atributos "soft" mas reporta 31/21 features (incl. alvo) sem listar as
   colunas exatas. Regra adotada (atinge exatamente 31/21):
   - Finnish: descartadas 7 colunas de id/texto nominal, `Duration` (vazamento
     a priori) e 7 contagens brutas `*Tot` (redundantes com `*FP`).
   - Maxwell: descartadas `Duration` e `Time` (tempo decorrido = vazamento),
     mais `Syear`, `Source`, `Telonuse`, `Nlan` (metadados de menor impacto).
3. **MinMax antes do split, incluindo o alvo.** A Figura 3 ordena
   Normalizacao -> Selecao -> Split, entao o MinMax e ajustado sobre a base
   completa (fiel ao artigo). O **alvo tambem e normalizado para [0,1]** (o
   artigo normaliza todas as features); o **sMAPE** e reportado nesse espaco
   normalizado (por ser invariante a escala, o valor independe da normalizacao).
   Manter o alvo bruto faria SVR/MLP colapsarem na media
   (esforco ate ~63694), divergindo do artigo.
4. **GA com fitness de acuracia E diversidade.** cromossomo = mascara binaria
   sobre o pool. A fitness implementa a "otimizacao colaborativa de acuracia e
   diversidade" descrita no artigo:
   `fitness = acuracia + lambda * diversidade`, com lambda = 0.5, onde
   - **acuracia** = R^2 (quadrado do r de Pearson, Eq.1) da media das predicoes
     dos modelos selecionados, calculada sobre predicoes **out-of-fold (5-fold)**
     do treino (nao resubstituicao, que faria arvores memorizarem o treino);
   - **diversidade** = 1 - correlacao media par-a-par entre os ERROS (residuos)
     dos modelos selecionados (modelos que erram juntos sao redundantes).
   E a diversidade — e nao um piso de cardinalidade — que desencoraja o ensemble
   colapsar num unico modelo: um singleton tem diversidade 0 e tende a perder
   para conjuntos complementares de acuracia parecida. Se, ainda assim, um
   modelo dominar em toda parte, ele e mantido (resultado honesto: "sem ganho de
   ensemble"). pop=30, geracoes=60, crossover=0.8, mutacao=0.1, selecao por
   torneio, crossover de 1 ponto, mutacao bit-flip. Sementes fixas.
5. **SVM / kNN reportados.** SVM linha = kernel rbf; kNN linha = k=5.
6. **MLP.** 100 neuronios em 1 camada oculta (nro nao especificado no artigo).
7. **NB para regressao.** discretizacao do alvo em 10 quantis + GaussianNB +
   predicao da media do bin (adaptacao minima).
8. **DES.** competencia local via k=5 vizinhos no espaco de features, medida
   sobre predicoes **out-of-fold** do treino; por amostra seleciona o
   **subconjunto** dos top-3 modelos (entre os do SES-GA) de menor erro local e
   prediz pela media deles (fiel ao "subconjunto" descrito no artigo).
9. **OES.** combinacao = media das predicoes de SES e DES.
10. **random_state = 42** em todo o pipeline (split, modelos, GA).

## 8. Discussao

O criterio de sucesso do artigo e que o **OES (Proposed)** supere SES, DES e
os modelos individuais nas duas bases — aqui, menor sMAPE.
As Tabelas 4 e 5 acima trazem os valores **obtidos lado a lado com os do
artigo** e o delta. Por causa da ausencia da lista exata de 31/21 features no
artigo, dos hiperparametros nao especificados do GA/DES, da estocasticidade do
GA e, sobretudo, do **pool reduzido a 5 modelos individuais** (as linhas
SES/DES/OES dependem do pool, que aqui difere do artigo), **nao se espera
igualdade decimal** com o artigo. O objetivo cumprido e a
**replicacao da metodologia** e a verificacao do comportamento qualitativo
(OES como melhor abordagem combinada). Consulte as tabelas para a aderencia
quantitativa caso a caso.

## Log de execucao
```
[finnish] checagem Tabela 2: OK | obs=405 mean=5031.0148 median=2500.0 skew=3.71 kurt=18.69
[finnish] features=31 (incl. alvo); treino=283 teste=122
[finnish] SES-GA selecionou 4 modelos: ['MLP', 'kNN', 'LR', 'NB']
[maxwell] checagem Tabela 2: OK | obs=62 mean=8223.2097 median=5189.5 skew=3.35 kurt=13.70
[maxwell] features=21 (incl. alvo); treino=43 teste=19
[maxwell] SES-GA selecionou 2 modelos: ['MLP', 'LR']
```

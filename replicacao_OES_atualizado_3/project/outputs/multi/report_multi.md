# Experimento multi-base — SES/DES/OES/OES-ponderado em 8 bases

Mesmo pipeline (pool de 5 modelos individuais → SES-GA com fitness de acurácia+diversidade → DES → OES por média → **OES-ponderado por competência (DW)** → sMAPE → Wilcoxon), aplicado a 8 bases (6 de SEE + 2 de regressão genérica, como contraste) em dois modos de pré-processamento. Métrica sempre no **esforço bruto** (alvo log-transformado só no treino quando assimétrico); menor sMAPE é melhor.

**Referências.** Artigo de origem (Omni-Ensemble Selection): Jadhav et al., *IEEE Access*, 2023. Combinação ponderada por competência local (Dynamic Weighting): Woods, Kegelmeyer & Bowyer, *IEEE TPAMI*, 19(4), 1997; survey em Cruz, Sabourin & Cavalcanti, *Information Fusion*, 41, 2018.

## Bases, categoria e procedência (sem duplicatas)

| Base | Categoria | Fonte |
|---|---|---|
| finnish | SEE | TIEKE (Finlandia), 1997; repositorio PROMISE/figshare. Base do artigo. |
| maxwell | SEE | K.D. Maxwell, banco comercial finlandes; Applied Statistics for Software Managers (Prentice-Hall, 2002); Zenodo. Base do artigo. |
| desharnais | SEE | J.M. Desharnais (1989), tese de mestrado, UQAM; 81 projetos canadenses; repositorio PROMISE. |
| china | SEE | China dataset (499 projetos por pontos de funcao); repositorio PROMISE / derivado do ISBSG. |
| kitchenham | SEE | Kitchenham, Pfleeger, McColl & Eagan (2002), 'An empirical study of maintenance and development estimation accuracy'; PROMISE. |
| coc81 | SEE | B. Boehm, Software Engineering Economics (Prentice-Hall, 1981); 63 projetos COCOMO; repositorio PROMISE (coc81). |
| debutanizer | regressao generica (nao-SEE) | Coluna debutanizadora (sensor virtual de processo quimico). Fortuna et al., Soft Sensors for Monitoring and Control of Industrial Processes (Springer, 2007); benchmark do OpenML. NAO e estimacao de esforco. |
| abalone | regressao generica (nao-SEE) | Abalone (prever idade/aneis a partir de medidas fisicas). Nash et al. (1994); UCI Machine Learning Repository. NAO e estimacao de esforco. |

> **debutanizer** e **abalone** foram incluídas a pedido para avaliar os 3 métodos, mas **não são** problemas de estimação de esforço de software — são benchmarks de regressão genérica. Servem de contraste: como têm features fortes, os 3 métodos atingem sMAPE baixo (~15%) nelas, evidenciando que o sMAPE alto nas bases de SEE é **intrínseco à dificuldade de estimar esforço**, não falha do método.

## Pré-processamento identificado por base (modo melhorado)

| Base | Linhas | Features (base→melh) | log alvo | Removidos no melhorado |
|---|---|---|---|---|
| finnish | 405 | 37→37 | sim | — |
| maxwell | 62 | 24→15 | sim | MI≈0: ['Har', 'Syear', 'T01', 'T03', 'T04', 'T05', 'T06', 'T13', 'Telonuse'] |
| desharnais | 77 | 8→6 | sim | corr>0.98: ['PointsAjust']; MI≈0: ['TeamExp'] |
| china | 499 | 10→10 | sim | constantes: ['Dev.Type'] |
| kitchenham | 135 | 5→4 | sim | MI≈0: ['First.estimate.method'] |
| coc81 | 63 | 15→10 | sim | constantes: ['docu', 'flex', 'pcon', 'prec', 'resl', 'ruse', 'site', 'team']; MI≈0: ['cplx', 'ltex', 'plex', 'pvol', 'sced'] |
| debutanizer | 2394 | 7→6 | sim | corr>0.98: ['u7'] |
| abalone | 4177 | 8→7 | sim | corr>0.98: ['diameter'] |

(IDs, datas, strings e colunas de **vazamento** — derivadas do esforço ou só conhecidas ao fim — são removidas nos dois modos. Ex.: China `PDR_*`/`N_effort`; `Duration`/`Length`/`Time`; COCOMO `months`.)

## O OES (Proposto) é o melhor? (holdout, posição entre os 9)

| Base | Modo | OES é o melhor em | rank mediano do OES | quem vence sMAPE |
|---|---|---|---|---|
| finnish | baseline | 0/1 métrica(s) | 4º | OES-pond |
| finnish | melhorado | 0/1 métrica(s) | 2º | SVM |
| maxwell | baseline | 0/1 métrica(s) | 5º | Static |
| maxwell | melhorado | 0/1 métrica(s) | 4º | SVM |
| desharnais | baseline | 0/1 métrica(s) | 2º | DES |
| desharnais | melhorado | 0/1 métrica(s) | 2º | DES |
| china | baseline | 0/1 métrica(s) | 6º | MLP |
| china | melhorado | 0/1 métrica(s) | 2º | SVM |
| kitchenham | baseline | 1/1 métrica(s) | 1º | Proposed |
| kitchenham | melhorado | 0/1 métrica(s) | 2º | DES |
| coc81 | baseline | 0/1 métrica(s) | 4º | NB |
| coc81 | melhorado | 0/1 métrica(s) | 5º | Static |
| debutanizer | baseline | 0/1 métrica(s) | 4º | kNN |
| debutanizer | melhorado | 0/1 métrica(s) | 3º | DES |
| abalone | baseline | 0/1 métrica(s) | 2º | OES-pond |
| abalone | melhorado | 0/1 métrica(s) | 3º | OES-pond |

## Teste de hipótese: de H0 para H1 (quem é quem)

O teste de Wilcoxon do artigo (Tabela 6) compara **predito × real** de cada modelo — diz se as predições diferem dos valores reais, mas não diz qual método é melhor. Para decidir **quem vence**, fazemos um teste **pareado método × método** sobre os erros absolutos por instância, em dois passos:

1. **H0**: os dois métodos têm o mesmo desempenho (mediana das diferenças de erro = 0). **H1 (bilateral)**: diferem. Calcula-se o p-valor de Wilcoxon pareado.
2. **Se p ≥ 0,05** → não rejeita H0 → *empate estatístico* (não dá para eleger vencedor). **Se p < 0,05** → rejeita H0; aí a **direção** do efeito (método com menor erro absoluto mediano, equivalente ao sinal predominante das diferenças) define a H1 específica *‘método A erra menos que B’* — é isso que responde **quem é quem**. Não basta dizer que rejeitou H0.

Para 4 métodos fazemos as 6 comparações par a par (SES×DES, SES×OES, DES×OES, SES×OES-pond, DES×OES-pond, OES×OES-pond). Com poucas comparações, pode-se ainda aplicar correção de Holm ao risco de múltiplos testes. (Tabela no modo melhorado, conjunto de teste; em bases com teste pequeno o poder do teste é baixo — daí muitos ‘empates’.)

> **Cuidado com o tamanho amostral.** Significância ≠ relevância prática. Em bases grandes (debutanizer n≈2,4k; abalone n≈4,2k) diferenças minúsculas já rejeitam H0; em bases pequenas (COCOMO81 tem ~19 pontos de teste) mesmo diferenças reais não atingem significância. Por isso o ranking por erro mediano acompanha o p-valor na tabela.

| Base | Categoria | Ranking (menor erro →) | Par | med\|err\| A | med\|err\| B | p | Rejeita H0 | Vencedor (H1) |
|---|---|---|---|---|---|---|---|---|
| finnish | SEE | OES > DES > SES > OES-pond | SES vs DES | 964.7 | 949.1 | 0.4172 | nao | empate |
| finnish | SEE | OES > DES > SES > OES-pond | SES vs OES | 964.7 | 892.2 | 0.1521 | nao | empate |
| finnish | SEE | OES > DES > SES > OES-pond | DES vs OES | 949.1 | 892.2 | 0.8191 | nao | empate |
| finnish | SEE | OES > DES > SES > OES-pond | SES vs OES-pond | 964.7 | 966.5 | 0.1023 | nao | empate |
| finnish | SEE | OES > DES > SES > OES-pond | DES vs OES-pond | 949.1 | 966.5 | 0.4457 | nao | empate |
| finnish | SEE | OES > DES > SES > OES-pond | OES vs OES-pond | 892.2 | 966.5 | 0.1689 | nao | empate |
| maxwell | SEE | OES > OES-pond > SES > DES | SES vs DES | 1852.8 | 1998.7 | 0.8906 | nao | empate |
| maxwell | SEE | OES > OES-pond > SES > DES | SES vs OES | 1852.8 | 1699.2 | 0.9843 | nao | empate |
| maxwell | SEE | OES > OES-pond > SES > DES | DES vs OES | 1998.7 | 1699.2 | 0.6507 | nao | empate |
| maxwell | SEE | OES > OES-pond > SES > DES | SES vs OES-pond | 1852.8 | 1834.4 | 0.6507 | nao | empate |
| maxwell | SEE | OES > OES-pond > SES > DES | DES vs OES-pond | 1998.7 | 1834.4 | 0.8906 | nao | empate |
| maxwell | SEE | OES > OES-pond > SES > DES | OES vs OES-pond | 1699.2 | 1834.4 | 0.9843 | nao | empate |
| desharnais | SEE | DES > OES > OES-pond > SES | SES vs DES | 1002.8 | 628.2 | 0.1875 | nao | empate |
| desharnais | SEE | DES > OES > OES-pond > SES | SES vs OES | 1002.8 | 855.0 | 0.16 | nao | empate |
| desharnais | SEE | DES > OES > OES-pond > SES | DES vs OES | 628.2 | 855.0 | 0.2768 | nao | empate |
| desharnais | SEE | DES > OES > OES-pond > SES | SES vs OES-pond | 1002.8 | 951.1 | 0.3748 | nao | empate |
| desharnais | SEE | DES > OES > OES-pond > SES | DES vs OES-pond | 628.2 | 951.1 | 0.1688 | nao | empate |
| desharnais | SEE | DES > OES > OES-pond > SES | OES vs OES-pond | 855.0 | 951.1 | 0.128 | nao | empate |
| china | SEE | DES > OES > OES-pond > SES | SES vs DES | 912.7 | 892.3 | 0.5935 | nao | empate |
| china | SEE | DES > OES > OES-pond > SES | SES vs OES | 912.7 | 902.5 | 0.3008 | nao | empate |
| china | SEE | DES > OES > OES-pond > SES | DES vs OES | 892.3 | 902.5 | 0.7166 | nao | empate |
| china | SEE | DES > OES > OES-pond > SES | SES vs OES-pond | 912.7 | 912.3 | 0.8182 | nao | empate |
| china | SEE | DES > OES > OES-pond > SES | DES vs OES-pond | 892.3 | 912.3 | 0.5793 | nao | empate |
| china | SEE | DES > OES > OES-pond > SES | OES vs OES-pond | 902.5 | 912.3 | 0.2786 | nao | empate |
| kitchenham | SEE | OES > DES > OES-pond > SES | SES vs DES | 375.0 | 341.1 | 0.0512 | nao | empate |
| kitchenham | SEE | OES > DES > OES-pond > SES | SES vs OES | 375.0 | 295.1 | 0.0185 | sim | OES |
| kitchenham | SEE | OES > DES > OES-pond > SES | DES vs OES | 341.1 | 295.1 | 0.184 | nao | empate |
| kitchenham | SEE | OES > DES > OES-pond > SES | SES vs OES-pond | 375.0 | 343.2 | 0.0019 | sim | OES-pond |
| kitchenham | SEE | OES > DES > OES-pond > SES | DES vs OES-pond | 341.1 | 343.2 | 0.1633 | nao | empate |
| kitchenham | SEE | OES > DES > OES-pond > SES | OES vs OES-pond | 295.1 | 343.2 | 0.0825 | nao | empate |
| coc81 | SEE | DES > OES > OES-pond > SES | SES vs DES | 115.9 | 82.4 | 0.768 | nao | empate |
| coc81 | SEE | DES > OES > OES-pond > SES | SES vs OES | 115.9 | 114.8 | 0.768 | nao | empate |
| coc81 | SEE | DES > OES > OES-pond > SES | DES vs OES | 82.4 | 114.8 | 0.768 | nao | empate |
| coc81 | SEE | DES > OES > OES-pond > SES | SES vs OES-pond | 115.9 | 115.8 | 0.6507 | nao | empate |
| coc81 | SEE | DES > OES > OES-pond > SES | DES vs OES-pond | 82.4 | 115.8 | 0.8288 | nao | empate |
| coc81 | SEE | DES > OES > OES-pond > SES | OES vs OES-pond | 114.8 | 115.8 | 0.8906 | nao | empate |
| debutanizer | regressao generica (nao-SEE) | DES > OES > OES-pond > SES | SES vs DES | 0.037 | 0.025 | 0.0 | sim | DES |
| debutanizer | regressao generica (nao-SEE) | DES > OES > OES-pond > SES | SES vs OES | 0.037 | 0.03 | 0.0 | sim | OES |
| debutanizer | regressao generica (nao-SEE) | DES > OES > OES-pond > SES | DES vs OES | 0.025 | 0.03 | 0.0002 | sim | DES |
| debutanizer | regressao generica (nao-SEE) | DES > OES > OES-pond > SES | SES vs OES-pond | 0.037 | 0.03 | 0.0 | sim | OES-pond |
| debutanizer | regressao generica (nao-SEE) | DES > OES > OES-pond > SES | DES vs OES-pond | 0.025 | 0.03 | 0.0001 | sim | DES |
| debutanizer | regressao generica (nao-SEE) | DES > OES > OES-pond > SES | OES vs OES-pond | 0.03 | 0.03 | 0.0651 | nao | empate |
| abalone | regressao generica (nao-SEE) | SES > OES-pond > OES > DES | SES vs DES | 1.081 | 1.113 | 0.0002 | sim | SES |
| abalone | regressao generica (nao-SEE) | SES > OES-pond > OES > DES | SES vs OES | 1.081 | 1.096 | 0.2473 | nao | empate |
| abalone | regressao generica (nao-SEE) | SES > OES-pond > OES > DES | DES vs OES | 1.113 | 1.096 | 0.0 | sim | OES |
| abalone | regressao generica (nao-SEE) | SES > OES-pond > OES > DES | SES vs OES-pond | 1.081 | 1.082 | 0.1724 | nao | empate |
| abalone | regressao generica (nao-SEE) | SES > OES-pond > OES > DES | DES vs OES-pond | 1.113 | 1.082 | 0.0 | sim | OES-pond |
| abalone | regressao generica (nao-SEE) | SES > OES-pond > OES > DES | OES vs OES-pond | 1.096 | 1.082 | 0.0496 | sim | OES-pond |

## Comparação por base — SES/DES/OES: baseline → melhorado (Δ)

### finnish

| Ens | sMAPE base→melh (Δ) |
|---|---|
| SES | 62.7818→51.5977 (-11.1841) |
| DES | 72.1375→52.2923 (-19.8452) |
| OES | 62.9916→51.1762 (-11.8153) |
| OES-pond | 60.8132→51.4191 (-9.3941) |

### maxwell

| Ens | sMAPE base→melh (Δ) |
|---|---|
| SES | 60.1489→36.8298 (-23.3191) |
| DES | 77.3874→43.2158 (-34.1716) |
| OES | 69.567→37.1334 (-32.4336) |
| OES-pond | 61.3379→36.8733 (-24.4646) |

### desharnais

| Ens | sMAPE base→melh (Δ) |
|---|---|
| SES | 39.7578→39.114 (-0.6438) |
| DES | 36.8222→30.18 (-6.6423) |
| OES | 38.215→34.9254 (-3.2896) |
| OES-pond | 38.8759→38.7039 (-0.172) |

### china

| Ens | sMAPE base→melh (Δ) |
|---|---|
| SES | 95.1667→69.1464 (-26.0203) |
| DES | 80.855→69.3395 (-11.5155) |
| OES | 87.5916→68.8549 (-18.7367) |
| OES-pond | 91.5962→69.4436 (-22.1525) |

### kitchenham

| Ens | sMAPE base→melh (Δ) |
|---|---|
| SES | 35.8875→35.051 (-0.8365) |
| DES | 32.6503→30.8749 (-1.7754) |
| OES | 26.3515→31.6308 (+5.2792) |
| OES-pond | 29.0918→33.2788 (+4.187) |

### coc81

| Ens | sMAPE base→melh (Δ) |
|---|---|
| SES | 122.4251→91.4067 (-31.0184) |
| DES | 110.8898→99.5429 (-11.3469) |
| OES | 120.0648→94.8122 (-25.2526) |
| OES-pond | 120.4083→92.0498 (-28.3586) |

### debutanizer

| Ens | sMAPE base→melh (Δ) |
|---|---|
| SES | 25.4821→25.5778 (+0.0957) |
| DES | 21.133→20.362 (-0.771) |
| OES | 22.7586→22.3933 (-0.3653) |
| OES-pond | 22.0454→22.5847 (+0.5392) |

### abalone

| Ens | sMAPE base→melh (Δ) |
|---|---|
| SES | 15.489→14.8515 (-0.6374) |
| DES | 15.1908→15.4146 (+0.2238) |
| OES | 15.0306→14.9643 (-0.0663) |
| OES-pond | 15.0232→14.8197 (-0.2035) |

> A robustez (mediana ± dp em CV repetida) é acrescentada por `python src/run_experiment_multi.py robustez` — recomendada porque o sMAPE no esforço bruto pode ser instável em bases de cauda pesada (um holdout único pode dar um sMAPE muito alto por causa de poucos casos extremos).

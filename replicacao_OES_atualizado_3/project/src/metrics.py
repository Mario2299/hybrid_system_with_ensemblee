"""
metrics.py — Metrica de avaliacao do projeto: sMAPE (Eq. 2 do artigo).

Decisao de projeto: reduzimos a avaliacao a UMA metrica, o sMAPE, por ser a
medida de acuracia de referencia em estimacao de esforco de software (erro
relativo, simetrico, invariante a escala e limitada a 0%..200%) e a destacada
no artigo de origem. As demais metricas do artigo (MRE, MASE, NSE, COD) foram
retiradas: MRE mede o mesmo eixo do sMAPE (e e assimetrica/instavel com alvos
pequenos); MASE pressupoe serie temporal ordenada, que nao existe em projetos
de software; e NSE e COD sao o mesmo construto (variancia explicada), redundantes
entre si. sMAPE e invariante a escala, entao nao muda se y for normalizado ou nao.
y = real, yhat = predito.
"""
import numpy as np


def smape(y, yhat):
    """Eq. 2 — symmetric MAPE em %, limites 0%..200%."""
    y = np.asarray(y, float); yhat = np.asarray(yhat, float)
    denom = np.abs(y) + np.abs(yhat)
    denom[denom == 0] = 1e-12          # evita divisao por zero
    return 100.0 * np.mean(2.0 * np.abs(y - yhat) / denom)


def all_metrics(y, yhat):
    """Retorna dict com a metrica do projeto (sMAPE)."""
    return {"sMAPE": smape(y, yhat)}

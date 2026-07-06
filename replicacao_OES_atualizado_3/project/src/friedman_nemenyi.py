"""
friedman_nemenyi.py — Teste de Friedman + pos-hoc de Nemenyi e diagrama de
distancia critica (CD diagram) para SES, DES, OES e OES-ponderado nas 8 bases.

Segue Demsar (2006), "Statistical Comparisons of Classifiers over Multiple Data
Sets", JMLR 7:1-30. Passos:
  1. Dentro de CADA base, ranqueia os 4 metodos pelo sMAPE (menor = rank 1;
     empates recebem rank medio).
  2. Tira o rank MEDIO de cada metodo ao longo das N bases.
  3. Teste de Friedman (omnibus, nao-parametrico) sobre os ranks; H0 = todos os
     metodos tem o mesmo rank medio. Reporta a estatistica chi-quadrado e a
     correcao F de Iman-Davenport (recomendada por Demsar).
  4. Se Friedman rejeita H0, pos-hoc de Nemenyi (compara TODOS os pares):
     dois metodos diferem se |rank_i - rank_j| >= CD, com
        CD = q_alpha * sqrt(k(k+1) / (6N)).
  5. Desenha o CD diagram: metodos numa regua de rank medio; barras horizontais
     ligam os que NAO diferem significativamente (rank dentro de uma CD).

Uso:  python src/friedman_nemenyi.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import rankdata, f as fdist, chi2 as chi2dist

import data_multi as dm
import run_experiment_multi as rm

METHODS = ["SES", "DES", "OES", "OES-DW"]
ROWKEY = {"SES": "Static", "DES": "DES", "OES": "Proposed", "OES-DW": "OES-pond"}
MODE = "melhorado"          # modo de pre-processamento usado no ranqueamento
ALPHA = 0.05

# Valores criticos q do teste de Nemenyi (Demsar 2006, Tabela 5), bilateral.
Q = {0.05: {2: 1.960, 3: 2.343, 4: 2.569, 5: 2.728, 6: 2.850,
            7: 2.949, 8: 3.031, 9: 3.102, 10: 3.164},
     0.10: {2: 1.645, 3: 2.052, 4: 2.291, 5: 2.459, 6: 2.589,
            7: 2.693, 8: 2.780, 9: 2.855, 10: 2.920}}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTFIG = os.path.join(ROOT, "outputs", "multi", "figures")
OUTTAB = os.path.join(ROOT, "outputs", "multi", "tables")


def smape_matrix(mode=MODE):
    """Matriz (N bases x k metodos) com o sMAPE de cada metodo por base."""
    M, bases = [], []
    for name in dm.DATASETS:
        rows = rm.rodar(name, mode)["rows"]
        M.append([rows[ROWKEY[m]]["sMAPE"] for m in METHODS])
        bases.append(name)
    return np.array(M, float), bases


def friedman_nemenyi(M, alpha=ALPHA):
    """Aplica Friedman + Nemenyi sobre a matriz (N x k) de sMAPE."""
    N, k = M.shape
    ranks = np.vstack([rankdata(row) for row in M])       # rank 1 = menor sMAPE
    Rj = ranks.mean(axis=0)                               # rank medio por metodo
    chi2 = 12.0 * N / (k * (k + 1)) * (np.sum(Rj ** 2) - k * (k + 1) ** 2 / 4.0)
    p_chi2 = float(chi2dist.sf(chi2, k - 1))
    denom = (N * (k - 1) - chi2)
    Ff = ((N - 1) * chi2 / denom) if denom > 0 else float("inf")
    df1, df2 = k - 1, (k - 1) * (N - 1)
    p_F = float(fdist.sf(Ff, df1, df2))
    cd = Q[alpha][k] * np.sqrt(k * (k + 1) / (6.0 * N))
    return dict(N=N, k=k, ranks=ranks, Rj=Rj, chi2=chi2, p_chi2=p_chi2,
                Ff=Ff, df1=df1, df2=df2, p_F=p_F, cd=cd, alpha=alpha)


def _cliques(order_ranks, cd):
    """Grupos maximais de metodos (em ordem de rank) com amplitude < CD =
    'nao significativamente diferentes'."""
    n = len(order_ranks)
    cl = []
    for i in range(n):
        j = i
        while j + 1 < n and (order_ranks[j + 1] - order_ranks[i]) < cd:
            j += 1
        if j > i:
            cl.append((i, j))
    return [c for c in cl
            if not any(d != c and d[0] <= c[0] and c[1] <= d[1] for d in cl)]


def cd_diagram(res, path):
    """Desenha o diagrama de distancia critica (estilo Nemenyi)."""
    Rj, cd, k = res["Rj"], res["cd"], res["k"]
    order = np.argsort(Rj)                    # do melhor (menor rank) ao pior
    names = [METHODS[i] for i in order]
    ranks = Rj[order]
    lo, hi = 1, k

    # Layout no estilo nativo da autorank/Orange (graph_ranks): eixo de ranks no
    # topo; cada metodo ligado por linha em cotovelo ao seu rotulo (nome + rank);
    # barras grossas unindo os metodos que NAO diferem (distancia de rank < CD).
    n_left = (k + 1) // 2
    fig, ax = plt.subplots(figsize=(9, 0.55 * k + 2.0))
    ax.set_xlim(lo - 0.7, hi + 0.7)
    ax.set_ylim(0, 1)
    ax.axis("off")

    yax = 0.72
    ax.plot([lo, hi], [yax, yax], "k-", lw=1.0)
    for t in range(lo, hi + 1):
        ax.plot([t, t], [yax, yax + 0.02], "k-", lw=1.0)
        ax.text(t, yax + 0.045, str(t), ha="center", va="bottom", fontsize=10)
    ax.text((lo + hi) / 2.0, yax + 0.11, "rank médio (menor = melhor)",
            ha="center", fontsize=9.5, color="#444")

    # regua da distancia critica
    yr = yax + 0.16
    ax.plot([lo, lo + cd], [yr, yr], "k-", lw=1.6)
    ax.plot([lo, lo], [yr - 0.015, yr + 0.015], "k-", lw=1.0)
    ax.plot([lo + cd, lo + cd], [yr - 0.015, yr + 0.015], "k-", lw=1.0)
    ax.text(lo + cd / 2.0, yr + 0.022, f"CD = {cd:.3f}",
            ha="center", va="bottom", fontsize=9.5)

    # rotulos: metade melhor (menor rank) a ESQUERDA, metade pior a DIREITA
    y0 = yax - 0.10
    step = (yax - 0.12) / max(n_left, k - n_left)
    for idx in range(k):
        r = ranks[idx]
        lbl = f"{names[idx]}  ({r:.2f})"
        if idx < n_left:
            y = y0 - idx * step
            ax.plot([r, r], [yax, y], "k-", lw=0.9)
            ax.plot([r, lo - 0.6], [y, y], "k-", lw=0.9)
            ax.text(lo - 0.66, y, lbl, ha="right", va="center", fontsize=10)
        else:
            y = y0 - (idx - n_left) * step
            ax.plot([r, r], [yax, y], "k-", lw=0.9)
            ax.plot([r, hi + 0.6], [y, y], "k-", lw=0.9)
            ax.text(hi + 0.66, y, lbl, ha="left", va="center", fontsize=10)

    # barras de nao-significancia (cliques), logo abaixo do eixo
    yb = yax - 0.03
    for (i, j) in _cliques(ranks, cd):
        ax.plot([ranks[i], ranks[j]], [yb, yb], "k-", lw=5,
                solid_capstyle="round")
        yb -= 0.03

    ax.set_title("Diagrama de distância crítica", fontsize=13,
                 fontweight="bold", pad=12)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    os.makedirs(OUTFIG, exist_ok=True)
    os.makedirs(OUTTAB, exist_ok=True)
    print(f"Ranqueando SES/DES/OES/OES-pond por sMAPE em {len(dm.DATASETS)} "
          f"bases (modo '{MODE}') ...")
    M, bases = smape_matrix()
    res = friedman_nemenyi(M)

    # tabela por base (sMAPE e rank) + ranks medios, em CSV
    import pandas as pd
    recs = []
    for b, row, rk in zip(bases, M, res["ranks"]):
        rec = {"base": b}
        for m, v, r in zip(METHODS, row, rk):
            rec[f"{m}_sMAPE"] = round(float(v), 2)
            rec[f"{m}_rank"] = float(r)
        recs.append(rec)
    recs.append({"base": "RANK MEDIO",
                 **{f"{m}_rank": round(float(res["Rj"][i]), 3)
                    for i, m in enumerate(METHODS)}})
    pd.DataFrame(recs).to_csv(os.path.join(OUTTAB, "friedman_ranks.csv"), index=False)

    # tabela de scores no formato da autorank: colunas = metodos, linhas = bases,
    # valores = sMAPE (usar order='ascending' na autorank -> menor sMAPE e melhor)
    df_score = pd.DataFrame({m: [res_sm[bi] for bi in range(len(bases))]
                             for m, res_sm in
                             zip(METHODS, [[M[bi][mi] for bi in range(len(bases))]
                                           for mi in range(len(METHODS))])},
                            index=bases)
    df_score.index.name = "base"
    df_score.to_csv(os.path.join(OUTTAB, "df_score_autorank.csv"))

    figpath = os.path.join(OUTFIG, "fig_cd_diagram_nemenyi.png")
    cd_diagram(res, figpath)

    print("\n=== Friedman ===")
    print(f"  chi2 = {res['chi2']:.3f} (df={res['k']-1}), p = {res['p_chi2']:.4f}")
    print(f"  Iman-Davenport F = {res['Ff']:.3f} "
          f"(df1={res['df1']}, df2={res['df2']}), p = {res['p_F']:.4f}")
    print("  rank medio:", {m: round(float(res['Rj'][i]), 3)
                            for i, m in enumerate(METHODS)})
    print(f"\n=== Nemenyi (alpha={res['alpha']}) ===")
    print(f"  CD = {res['cd']:.3f}")
    order = np.argsort(res["Rj"])
    for a in range(len(METHODS)):
        for b2 in range(a + 1, len(METHODS)):
            i, j = order[a], order[b2]
            diff = abs(res["Rj"][i] - res["Rj"][j])
            flag = "DIFERE" if diff >= res["cd"] else "empatados"
            print(f"  {METHODS[i]:9s} vs {METHODS[j]:9s}: "
                  f"|dif rank| = {diff:.3f}  -> {flag}")
    print(f"\n  figura: {figpath}")
    print(f"  tabela: {os.path.join(OUTTAB, 'friedman_ranks.csv')}")


if __name__ == "__main__":
    main()

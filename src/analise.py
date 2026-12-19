"""Limpa a base de vendas e gera relatório com os indicadores da loja."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent.parent


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates().copy()
    df["canal"] = df["canal"].fillna("nao_informado")
    df["categoria"] = df["categoria"].str.strip().str.title()
    df["data_pedido"] = pd.to_datetime(df["data_pedido"])
    df["receita"] = df["quantidade"] * df["preco_unitario"]
    return df


def main() -> None:
    bruto = pd.read_csv(BASE / "dados" / "vendas_brutas.csv")
    df = limpar(bruto)
    df.to_csv(BASE / "dados" / "vendas_limpas.csv", index=False)

    faturamento = df["receita"].sum()
    pedidos = df["id_pedido"].nunique()
    ticket = faturamento / pedidos
    por_mes = df.groupby(df["data_pedido"].dt.to_period("M"))["receita"].sum()
    top_produtos = df.groupby("produto")["receita"].sum().sort_values(ascending=False).head(5)
    por_canal = df.groupby("canal")["receita"].sum().sort_values(ascending=False)

    relatorio = [
        "# Relatório de vendas",
        "",
        f"- Linhas brutas: {len(bruto)} | linhas após limpeza: {len(df)}",
        f"- Faturamento total: R$ {faturamento:,.2f}",
        f"- Pedidos: {pedidos} | Ticket médio: R$ {ticket:,.2f}",
        "",
        "## Faturamento por mês",
        *[f"- {mes}: R$ {valor:,.2f}" for mes, valor in por_mes.items()],
        "",
        "## Top 5 produtos por receita",
        *[f"- {nome}: R$ {valor:,.2f}" for nome, valor in top_produtos.items()],
        "",
        "## Receita por canal",
        *[f"- {canal}: R$ {valor:,.2f}" for canal, valor in por_canal.items()],
        "",
    ]
    (BASE / "relatorios" / "relatorio.md").write_text("\n".join(relatorio), encoding="utf-8")

    fig, eixo = plt.subplots(figsize=(8, 4))
    por_mes.plot(kind="bar", ax=eixo, color="#7b4b94")
    eixo.set_title("Faturamento por mês")
    eixo.set_ylabel("R$")
    plt.tight_layout()
    plt.savefig(BASE / "relatorios" / "faturamento_por_mes.png", dpi=150)
    print("\n".join(relatorio))


if __name__ == "__main__":
    main()

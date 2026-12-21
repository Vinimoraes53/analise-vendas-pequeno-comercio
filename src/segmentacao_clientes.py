"""Segmentação de clientes por RFM: Recência, Frequência e Valor.

Para cada cliente calculamos três números simples:
- Recência: há quantos dias foi a última compra (menor = comprou há pouco)
- Frequência: quantos pedidos a pessoa já fez
- Valor: quanto já gastou no total

Com esses três números separamos os clientes em grupos (segmentos) para a
loja saber quem merece atenção primeiro: quem compra sempre, quem está
sumindo e quem comprou uma vez só.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent.parent


def calcular_rfm(df: pd.DataFrame, data_referencia: pd.Timestamp | None = None) -> pd.DataFrame:
    """Calcula recência, frequência e valor por cliente."""
    df = df.copy()
    df["data_pedido"] = pd.to_datetime(df["data_pedido"])
    if "receita" not in df.columns:
        df["receita"] = df["quantidade"] * df["preco_unitario"]
    if data_referencia is None:
        # Um dia depois da última venda: ninguém fica com recência zero.
        data_referencia = df["data_pedido"].max() + pd.Timedelta(days=1)

    rfm = df.groupby("cliente").agg(
        ultima_compra=("data_pedido", "max"),
        frequencia=("id_pedido", "nunique"),
        valor=("receita", "sum"),
    )
    rfm["recencia_dias"] = (data_referencia - rfm["ultima_compra"]).dt.days
    return rfm.drop(columns="ultima_compra").reset_index()


def classificar(rfm: pd.DataFrame) -> pd.DataFrame:
    """Separa cada cliente em um segmento a partir do RFM.

    Regras (pensadas para a realidade de uma loja pequena):
    - Campeões: compraram há pouco (até 45 dias), voltaram (3+ pedidos)
      e gastaram acima da mediana.
    - Fiéis: voltaram (3+ pedidos), mas compraram há mais tempo ou gastam menos.
    - Novos promissores: 1 ou 2 pedidos, mas compra recente (até 45 dias).
    - Em risco: já voltaram antes (2+ pedidos) e sumiram há mais de 90 dias.
    - Compraram uma vez: 1 pedido e já faz mais de 45 dias.
    """
    mediana_valor = rfm["valor"].median()

    def segmento(linha: pd.Series) -> str:
        recente = linha["recencia_dias"] <= 45
        sumiu = linha["recencia_dias"] > 90
        voltou = linha["frequencia"] >= 3
        if recente and voltou and linha["valor"] >= mediana_valor:
            return "Campeões"
        if sumiu and linha["frequencia"] >= 2:
            return "Em risco"
        if voltou:
            return "Fiéis"
        if recente:
            return "Novos promissores"
        return "Compraram uma vez"

    rfm = rfm.copy()
    rfm["segmento"] = rfm.apply(segmento, axis=1)
    return rfm


def main() -> None:
    vendas = pd.read_csv(BASE / "dados" / "vendas_limpas.csv")
    clientes = classificar(calcular_rfm(vendas))

    resumo = (
        clientes.groupby("segmento")
        .agg(clientes=("cliente", "count"), receita=("valor", "sum"),
             ticket_medio_cliente=("valor", "mean"))
        .reindex(["Campeões", "Fiéis", "Novos promissores", "Em risco", "Compraram uma vez"])
        .dropna(how="all")
    )
    receita_total = resumo["receita"].sum()
    resumo["participacao_receita_%"] = (resumo["receita"] / receita_total * 100).round(1)

    clientes.sort_values("valor", ascending=False).to_csv(
        BASE / "relatorios" / "clientes_segmentados.csv", index=False
    )

    linhas = [
        "# Segmentação de clientes (RFM)",
        "",
        "Recência = dias desde a última compra. Frequência = nº de pedidos. "
        "Valor = total gasto.",
        "",
        f"- Clientes analisados: {len(clientes)}",
        "",
        "| Segmento | Clientes | Receita | % da receita | Gasto médio por cliente |",
        "|---|---|---|---|---|",
    ]
    for nome, linha in resumo.iterrows():
        linhas.append(
            f"| {nome} | {int(linha['clientes'])} | R$ {linha['receita']:,.2f} | "
            f"{linha['participacao_receita_%']:.1f}% | R$ {linha['ticket_medio_cliente']:,.2f} |"
        )
    linhas += [
        "",
        "## O que fazer com cada grupo",
        "- **Campeões**: cuidar bem, são quem mais traz dinheiro; avisar primeiro das novidades.",
        "- **Fiéis**: manter o contato para virarem campeões.",
        "- **Novos promissores**: chamar de volta rápido para a segunda compra.",
        "- **Em risco**: já compraram mais de uma vez e sumiram; vale uma mensagem de retorno.",
        "- **Compraram uma vez**: custo de recuperar é maior; esforço menor aqui.",
        "",
    ]
    (BASE / "relatorios" / "segmentacao_clientes.md").write_text(
        "\n".join(linhas), encoding="utf-8"
    )

    fig, eixo = plt.subplots(figsize=(8, 4))
    resumo["clientes"].plot(kind="bar", ax=eixo, color="#7b4b94")
    eixo.set_title("Clientes por segmento (RFM)")
    eixo.set_ylabel("Clientes")
    eixo.set_xlabel("")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(BASE / "relatorios" / "clientes_por_segmento.png", dpi=150)
    print("\n".join(linhas))


if __name__ == "__main__":
    main()

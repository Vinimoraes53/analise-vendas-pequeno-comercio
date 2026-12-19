"""Gera uma base de vendas de estudo, com sujeira proposital para a limpeza."""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(53)
BASE = Path(__file__).resolve().parent.parent

produtos = [
    ("Vestido Floral", "Vestidos", 89.90), ("Macacão Verde", "Macacões", 119.90),
    ("Blusa Cropped", "Blusas", 49.90), ("Calça Jeans", "Calças", 129.90),
    ("Saia Midi", "Saias", 69.90), ("Camiseta Básica", "Camisetas", 39.90),
    ("Conjunto Roxo", "Conjuntos", 99.90), ("Shorts Alfaiataria", "Shorts", 59.90),
]
canais = ["loja", "instagram", "olx", "mercado_livre", "enjoei"]

linhas = []
inicio = date(2026, 7, 1)
for pedido in range(1, 601):
    dia = inicio + timedelta(days=random.randint(0, 170))
    nome, categoria, preco = random.choice(produtos)
    linhas.append({
        "id_pedido": pedido,
        "data_pedido": dia.isoformat(),
        "cliente": f"Cliente {random.randint(1, 180):03d}",
        "produto": nome,
        "categoria": categoria,
        "quantidade": random.choices([1, 2, 3], weights=[75, 20, 5])[0],
        "preco_unitario": preco,
        "canal": random.choice(canais),
    })

df = pd.DataFrame(linhas)
# Sujeira proposital: duplicados, valor faltando e categoria com caixa errada
df = pd.concat([df, df.sample(12, random_state=1)], ignore_index=True)
df.loc[df.sample(8, random_state=2).index, "canal"] = None
df.loc[df.sample(15, random_state=3).index, "categoria"] = df["categoria"].str.upper()

saida = BASE / "dados" / "vendas_brutas.csv"
df.to_csv(saida, index=False)
print(f"Base gerada: {saida} ({len(df)} linhas)")

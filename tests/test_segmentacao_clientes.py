"""Testes da segmentação RFM com uma base pequena feita à mão."""
import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from segmentacao_clientes import calcular_rfm, classificar  # noqa: E402


def base_exemplo() -> pd.DataFrame:
    # Referência implícita: última venda 2026-12-18 -> referência 2026-12-19.
    return pd.DataFrame([
        # Ana: 3 pedidos recentes e gasto alto -> Campeões
        {"id_pedido": 1, "data_pedido": "2026-12-18", "cliente": "Ana",
         "quantidade": 1, "preco_unitario": 100.0, "receita": 100.0},
        {"id_pedido": 2, "data_pedido": "2026-12-10", "cliente": "Ana",
         "quantidade": 1, "preco_unitario": 100.0, "receita": 100.0},
        {"id_pedido": 3, "data_pedido": "2026-11-20", "cliente": "Ana",
         "quantidade": 1, "preco_unitario": 100.0, "receita": 100.0},
        # Bia: 2 pedidos e sumiu há mais de 90 dias -> Em risco
        {"id_pedido": 4, "data_pedido": "2026-08-01", "cliente": "Bia",
         "quantidade": 1, "preco_unitario": 50.0, "receita": 50.0},
        {"id_pedido": 5, "data_pedido": "2026-07-15", "cliente": "Bia",
         "quantidade": 1, "preco_unitario": 50.0, "receita": 50.0},
        # Caio: 1 pedido recente -> Novos promissores
        {"id_pedido": 6, "data_pedido": "2026-12-15", "cliente": "Caio",
         "quantidade": 1, "preco_unitario": 40.0, "receita": 40.0},
        # Duda: 1 pedido antigo -> Compraram uma vez
        {"id_pedido": 7, "data_pedido": "2026-09-01", "cliente": "Duda",
         "quantidade": 1, "preco_unitario": 40.0, "receita": 40.0},
    ])


class TestSegmentacao(unittest.TestCase):
    def setUp(self):
        self.clientes = classificar(calcular_rfm(base_exemplo())).set_index("cliente")

    def test_rfm_da_ana(self):
        ana = self.clientes.loc["Ana"]
        self.assertEqual(ana["recencia_dias"], 1)
        self.assertEqual(ana["frequencia"], 3)
        self.assertEqual(ana["valor"], 300.0)

    def test_segmentos(self):
        self.assertEqual(self.clientes.loc["Ana", "segmento"], "Campeões")
        self.assertEqual(self.clientes.loc["Bia", "segmento"], "Em risco")
        self.assertEqual(self.clientes.loc["Caio", "segmento"], "Novos promissores")
        self.assertEqual(self.clientes.loc["Duda", "segmento"], "Compraram uma vez")


if __name__ == "__main__":
    unittest.main()

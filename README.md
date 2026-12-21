# Análise de Vendas para Pequeno Comércio 📊

Projeto de estudo e portfólio que estou construindo a partir do que aprendo em Ciência de Dados na UFRRJ: banco de dados, análise de dados e engenharia de processos aplicados a um problema real de comércio.

A pergunta do projeto é simples: **para onde está indo o dinheiro da loja, e o que fazer com essa informação?**

## O que o projeto faz
- Modela um banco de dados de vendas (clientes, produtos, pedidos e itens)
- Gera e limpa uma base de vendas para estudo
- Calcula faturamento, ticket médio, produtos mais vendidos, vendas por mês e por categoria
- Aponta produtos parados em estoque e clientes que mais compram
- Segmenta os clientes por RFM (recência, frequência e valor): campeões, fiéis, novos promissores, em risco e quem comprou uma vez
- Gera relatório e gráficos para decisão

## Tecnologias
- Python (pandas e matplotlib)
- SQL / PostgreSQL (modelagem e consultas)
- Power BI (dashboard, em construção)
- Nuvem para dados (em estudo)
- Git e GitHub

## Estrutura
- `dados/` — base de vendas de estudo
- `sql/` — criação das tabelas e consultas de análise
- `src/` — código Python de geração, limpeza e análise
- `relatorios/` — resultados e gráficos gerados

## Como rodar
```bash
pip install -r requirements.txt
python src/gerar_dados.py
python src/analise.py
python src/segmentacao_clientes.py
python -m unittest discover -s tests
```

Projeto em construção, um avanço de cada vez. 🙏

📍 Três Rios/RJ · [LinkedIn](https://www.linkedin.com/in/vinicios-moraes/)

-- Faturamento por mês
SELECT DATE_TRUNC('month', p.data_pedido) AS mes,
       SUM(i.quantidade * i.preco_unitario) AS faturamento,
       COUNT(DISTINCT p.id_pedido) AS pedidos
FROM pedidos p
JOIN itens_pedido i ON i.id_pedido = p.id_pedido
GROUP BY mes
ORDER BY mes;

-- Produtos mais vendidos
SELECT pr.nome, pr.categoria,
       SUM(i.quantidade) AS unidades,
       SUM(i.quantidade * i.preco_unitario) AS receita
FROM itens_pedido i
JOIN produtos pr ON pr.id_produto = i.id_produto
GROUP BY pr.nome, pr.categoria
ORDER BY receita DESC
LIMIT 10;

-- Ticket médio
SELECT AVG(total) AS ticket_medio
FROM (
    SELECT p.id_pedido, SUM(i.quantidade * i.preco_unitario) AS total
    FROM pedidos p
    JOIN itens_pedido i ON i.id_pedido = p.id_pedido
    GROUP BY p.id_pedido
) t;

-- Produtos parados: estoque alto e pouca venda
SELECT pr.nome, pr.estoque, COALESCE(SUM(i.quantidade), 0) AS unidades_vendidas
FROM produtos pr
LEFT JOIN itens_pedido i ON i.id_produto = pr.id_produto
GROUP BY pr.nome, pr.estoque
ORDER BY pr.estoque DESC, unidades_vendidas ASC;

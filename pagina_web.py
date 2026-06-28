"""Pagina web para exibicao dos dados da tabela principal."""
import os
import webbrowser

from rich.console import Console
from rich.panel import Panel

import database as db

console = Console()
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


def gerar_pagina_web():
    console.print(Panel(
        "[bold green]PAGINA WEB - CATALOGO DE PRODUTOS[/bold green]",
        border_style="green",
        expand=False,
    ))

    produtos = db.prod_listar()
    if not produtos:
        console.print("[yellow]Nenhum produto cadastrado para exibir.[/yellow]")
        return

    total_estoque = sum(p["estoque"] for p in produtos)
    total_valor = sum(p["preco"] * p["estoque"] for p in produtos)
    cards = []

    for produto in produtos:
        status = "Ativo" if produto["ativo"] else "Inativo"
        cards.append(f"""
        <article class="card">
          <div class="topo">
            <strong>#{produto["id"]} - {produto["nome"]}</strong>
            <span>{status}</span>
          </div>
          <p>{produto.get("descricao") or "Sem descricao"}</p>
          <dl>
            <div><dt>Categoria</dt><dd>{produto.get("categoria_nome", "Sem categoria")}</dd></div>
            <div><dt>Preco</dt><dd>R$ {produto["preco"]:,.2f}</dd></div>
            <div><dt>Estoque</dt><dd>{produto["estoque"]}</dd></div>
          </dl>
        </article>
        """)

    html = f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Catalogo de Produtos</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 0; background: #f4f6f8; color: #222; }}
    header {{ background: #1f2937; color: white; padding: 28px 36px; }}
    header h1 {{ margin: 0 0 10px; }}
    .resumo {{ display: flex; gap: 18px; flex-wrap: wrap; color: #d1d5db; }}
    main {{ padding: 28px 36px; display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; }}
    .card {{ background: white; border: 1px solid #d9dee5; border-radius: 8px; padding: 16px; }}
    .topo {{ display: flex; justify-content: space-between; gap: 12px; border-bottom: 1px solid #eef1f4; padding-bottom: 10px; }}
    .topo span {{ color: #2563eb; font-weight: bold; }}
    p {{ color: #555; min-height: 42px; }}
    dl {{ display: grid; gap: 8px; margin: 0; }}
    dt {{ font-size: 12px; text-transform: uppercase; color: #667085; }}
    dd {{ margin: 2px 0 0; font-weight: bold; }}
  </style>
</head>
<body>
  <header>
    <h1>Catalogo de Produtos</h1>
    <div class="resumo">
      <span>{len(produtos)} produtos</span>
      <span>{total_estoque} unidades em estoque</span>
      <span>R$ {total_valor:,.2f} em estoque</span>
    </div>
  </header>
  <main>
    {''.join(cards)}
  </main>
</body>
</html>"""

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    caminho = os.path.join(OUTPUT_DIR, "catalogo_produtos.html")
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(html)

    console.print(f"[green]Pagina salva em:[/green] {caminho}")
    webbrowser.open(f"file://{os.path.abspath(caminho)}")
    console.print("[green]Pagina aberta no navegador.[/green]")

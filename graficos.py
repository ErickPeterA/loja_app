"""Grafico comparativo agrupado da tabela principal."""
import os
import webbrowser

from rich.console import Console
from rich.panel import Panel

import database as db

console = Console()
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


def gerar_grafico():
    console.print(Panel(
        "[bold yellow]GRAFICO COMPARATIVO - PRODUTOS POR CATEGORIA[/bold yellow]",
        border_style="yellow",
        expand=False,
    ))

    grupos = db.prod_por_categoria()
    if not grupos:
        console.print("[yellow]Sem dados para gerar grafico.[/yellow]")
        return

    max_qtd = max(g["quantidade"] for g in grupos.values()) or 1
    max_estoque = max(g["estoque_total"] for g in grupos.values()) or 1
    linhas = []

    for categoria, dados in grupos.items():
        qtd_pct = int((dados["quantidade"] / max_qtd) * 100)
        estoque_pct = int((dados["estoque_total"] / max_estoque) * 100)
        linhas.append(f"""
        <section class="grupo">
          <h2>{categoria}</h2>
          <div class="bar-row">
            <span>Produtos ({dados["quantidade"]})</span>
            <div class="bar"><div class="fill produtos" style="width:{qtd_pct}%"></div></div>
          </div>
          <div class="bar-row">
            <span>Estoque ({dados["estoque_total"]})</span>
            <div class="bar"><div class="fill estoque" style="width:{estoque_pct}%"></div></div>
          </div>
          <p>Valor em estoque: R$ {dados["valor_total"]:,.2f}</p>
        </section>
        """)

    html = f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Grafico por Categoria</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 32px; background: #f6f7f9; color: #222; }}
    h1 {{ margin-bottom: 6px; }}
    .sub {{ color: #666; margin-bottom: 24px; }}
    .grupo {{ background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 18px; margin-bottom: 14px; }}
    h2 {{ font-size: 18px; margin: 0 0 12px; }}
    .bar-row {{ display: grid; grid-template-columns: 150px 1fr; gap: 12px; align-items: center; margin: 8px 0; }}
    .bar {{ height: 18px; background: #e8ebef; border-radius: 999px; overflow: hidden; }}
    .fill {{ height: 100%; }}
    .produtos {{ background: #3578e5; }}
    .estoque {{ background: #22a06b; }}
    p {{ color: #555; margin: 12px 0 0; }}
  </style>
</head>
<body>
  <h1>Grafico comparativo por categoria</h1>
  <div class="sub">Agrupamento da tabela principal: produtos</div>
  {''.join(linhas)}
</body>
</html>"""

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    caminho = os.path.join(OUTPUT_DIR, "grafico_produtos_por_categoria.html")
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(html)

    console.print(f"[green]Grafico salvo em:[/green] {caminho}")
    webbrowser.open(f"file://{os.path.abspath(caminho)}")
    console.print("[green]Grafico aberto no navegador.[/green]")

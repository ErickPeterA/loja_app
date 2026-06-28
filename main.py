#!/usr/bin/env python3
import os
import sys

from rich.console import Console
from rich.prompt import Prompt

sys.path.insert(0, os.path.dirname(__file__))

console = Console()


def exibir_banner():
    console.print("[bold cyan]LOJA AVENIDA[/bold cyan]")
    console.print("[white]Produtos e Categorias - Python + Neon/PostgreSQL[/white]\n")


def exibir_menu_principal():
    console.print("[bold white]MENU PRINCIPAL[/bold white]")
    console.print("[cyan]1[/cyan] - Gerenciar categorias")
    console.print("[magenta]2[/magenta] - Gerenciar produtos")
    console.print("[blue]3[/blue] - Pesquisa avancada")
    console.print("[yellow]4[/yellow] - Grafico comparativo")
    console.print("[green]5[/green] - Pagina web")
    console.print("[white]6[/white] - Backup CSV/JSON")
    console.print("[dim]0[/dim] - Sair")


def preparar_banco():
    import database as db
    if not db.USE_DEMO_MODE:
        db.init_db()


def mostrar_resumo():
    import database as db
    try:
        prods = db.prod_listar()
        cats = db.cat_listar()
        valor = sum(p["preco"] * p["estoque"] for p in prods)
        console.print(f"[dim]Modo: {db.modo_atual()}[/dim]")
        console.print(f"[dim]Categorias: {len(cats)} | Produtos: {len(prods)} | Estoque: R$ {valor:,.2f}[/dim]\n")
    except Exception as erro:
        console.print(f"[yellow]Resumo indisponivel: {erro}[/yellow]\n")


def main():
    console.clear()
    exibir_banner()
    preparar_banco()
    mostrar_resumo()

    from backup import gerar_backup
    from crud_categorias import menu_categorias
    from crud_produtos import menu_produtos
    from graficos import gerar_grafico
    from pagina_web import gerar_pagina_web
    from pesquisa import pesquisa_avancada

    while True:
        exibir_menu_principal()
        op = Prompt.ask("[bold bright_blue]Escolha uma opcao[/bold bright_blue]",
                        choices=["0", "1", "2", "3", "4", "5", "6"])
        console.print()

        try:
            if op == "1":
                menu_categorias()
            elif op == "2":
                menu_produtos()
            elif op == "3":
                pesquisa_avancada()
                Prompt.ask("[dim]Pressione Enter para continuar...[/dim]", default="")
            elif op == "4":
                gerar_grafico()
                Prompt.ask("[dim]Pressione Enter para continuar...[/dim]", default="")
            elif op == "5":
                gerar_pagina_web()
                Prompt.ask("[dim]Pressione Enter para continuar...[/dim]", default="")
            elif op == "6":
                gerar_backup()
                Prompt.ask("[dim]Pressione Enter para continuar...[/dim]", default="")
            elif op == "0":
                console.print("[bold white]Obrigado por usar o sistema![/bold white]")
                sys.exit(0)
        except KeyboardInterrupt:
            console.print("\n[dim]Operacao cancelada.[/dim]")
        except Exception as erro:
            console.print(f"\n[bold red]Erro:[/bold red] {erro}")
            Prompt.ask("[dim]Pressione Enter para continuar...[/dim]", default="")

        console.print()


if __name__ == "__main__":
    main()

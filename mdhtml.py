import markdown
import os
import argparse

def gerar_relatorio_html(caminho_md, caminho_html):
    if not os.path.exists(caminho_md):
        print(f"Erro: O arquivo de entrada '{caminho_md}' não foi encontrado.")
        return

    with open(caminho_md, 'r', encoding='utf-8') as f:
        texto_md = f.read()

    # Adicionada a extensão 'toc' (Table of Contents)
    conteudo_html = markdown.markdown(texto_md, extensions=['extra', 'tables', 'fenced_code', 'toc'])

    template_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório</title>
    <style>
        :root {{
            --cor-fundo: #ffffff;
            --cor-fundo-fim: #f0fdf4;
            --cor-texto: #1f2937;
            --cor-titulo: #166534;
            --cor-destaque: #16a34a;
            --cor-borda: #bbf7d0;
            --cor-suave: #f0fdf4;
        }}
        body {{
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            background: linear-gradient(135deg, var(--cor-fundo) 0%, var(--cor-fundo-fim) 100%);
            background-attachment: fixed;
            color: var(--cor-texto);
            line-height: 1.6;
            margin: 0;
            padding: 40px 20px;
            display: flex;
            justify-content: center;
        }}
        .relatorio-container {{
            background-color: #ffffff;
            width: 100%;
            max-width: 850px;
            padding: 50px 70px;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }}
        h1, h2, h3, h4 {{
            color: var(--cor-titulo);
            margin-top: 1.5em;
            margin-bottom: 0.5em;
        }}
        h1 {{
            font-size: 2.5em;
            border-bottom: 3px solid var(--cor-destaque);
            padding-bottom: 10px;
            margin-top: 0;
        }}
        h2 {{
            font-size: 1.8em;
            border-bottom: 1px solid var(--cor-borda);
            padding-bottom: 8px;
        }}
        
        /* --- ESTILIZAÇÃO DO ÍNDICE (TOC) --- */
        .toc {{
            background-color: var(--cor-suave);
            border: 1px solid var(--cor-borda);
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0 30px 0;
            box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);
        }}
        .toc .toctitle {{
            font-weight: bold;
            font-size: 1.2em;
            color: var(--cor-titulo);
            margin-top: 0;
            margin-bottom: 10px;
        }}
        .toc ul {{
            list-style-type: none;
            padding-left: 20px;
            margin: 0;
        }}
        .toc > ul {{
            padding-left: 0;
        }}
        .toc li {{
            margin-bottom: 8px;
        }}
        .toc a {{
            text-decoration: none;
            color: var(--cor-destaque);
            transition: color 0.2s;
        }}
        .toc a:hover {{
            color: #15803d;
            text-decoration: underline;
        }}
        /* ----------------------------------- */

        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 25px 0;
            font-size: 0.95em;
        }}
        th, td {{
            padding: 12px 15px;
            border: 1px solid var(--cor-borda);
            text-align: left;
        }}
        th {{
            background-color: #dcfce7;
            color: var(--cor-titulo);
            font-weight: 600;
        }}
        tr:nth-child(even) {{
            background-color: #f7fef9;
        }}
        blockquote {{
            border-left: 4px solid var(--cor-destaque);
            background-color: var(--cor-suave);
            margin: 20px 0;
            padding: 15px 20px;
            font-style: italic;
        }}
        code {{
            background-color: #dcfce7;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: 'Courier New', Courier, monospace;
            font-size: 0.9em;
        }}
        pre code {{
            display: block;
            padding: 15px;
            overflow-x: auto;
            background-color: #14532d;
            color: #f0fdf4;
        }}
        img {{
            width: 100%;
            height: 400px;
            object-fit: fill;
            display: block;
            margin: 20px 0;
            border-radius: 8px;
            border: 1px solid var(--cor-borda);
        }}
        @media (max-width: 600px) {{
            .relatorio-container {{
                padding: 30px 20px;
            }}
            img {{
                height: 250px;
            }}
        }}
    </style>
</head>
<body>
    <div class="relatorio-container">
        {conteudo_html}
    </div>
</body>
</html>
"""

    # Cria o diretório de saída caso não exista
    os.makedirs(os.path.dirname(caminho_html), exist_ok=True)

    with open(caminho_html, 'w', encoding='utf-8') as f:
        f.write(template_html)
    
    print(f"Sucesso! Relatório gerado em: {caminho_html}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Converte arquivos Markdown em um Relatório HTML estilizado com Índice.")
    
    parser.add_argument("entrada", nargs="?", default="./reports/relatorio.md", help="Caminho do arquivo Markdown")
    parser.add_argument("saida", nargs="?", default="./reports/html/relatorio.html", help="Caminho do arquivo HTML")
    
    args = parser.parse_args()
    
    gerar_relatorio_html(args.entrada, args.saida)
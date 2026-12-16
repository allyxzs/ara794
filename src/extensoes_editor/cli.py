import json
import sys

from .core import grafico_svg, relatorio_demo, resumo_texto, validar_extensao
from .server import PORTA, servir

VERSAO = "1.0.0"
USO = f"""ARA 794 — Extensões de Editor (estojo de lápis)
O manifesto da sua extensão (VS Code e afins) conferido antes de empacotar.
Nada é instalado nem publicado; nada sai da máquina.

Uso:
  ara794 demo                      validação determinística do exemplo
  ara794 validar <extensao.json>   valida manifesto (+arquivos) do JSON
  ara794 validar <arq> --json      relatório em JSON
  ara794 grafico [arquivo]         gera o SVG do estojo (ou stdout)
  ara794 serve                     interface web em http://127.0.0.1:{PORTA}
  ara794 --version | --help
"""


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("--help", "-h", "ajuda"):
        print(USO)
        return 0
    comando, resto = args[0], args[1:]
    if comando in ("--version", "-v"):
        print("ara794", VERSAO)
        return 0
    if comando == "demo":
        print(resumo_texto(relatorio_demo()), end="")
        return 0
    if comando == "grafico":
        if resto:
            with open(resto[0], "w", encoding="utf-8") as f:
                f.write(grafico_svg())
        else:
            print(grafico_svg(), end="")
        return 0
    if comando == "serve":
        servir()
        return 0
    if comando == "validar":
        json_out = "--json" in resto
        resto = [a for a in resto if a != "--json"]
        texto = open(resto[0], encoding="utf-8").read() if resto and resto[0] != "-" else sys.stdin.read()
        dados = json.loads(texto)
        rel = validar_extensao(dados.get("manifesto", dados), dados.get("arquivos"))
        if json_out:
            print(json.dumps(rel, ensure_ascii=False, indent=2))
        else:
            print(resumo_texto(rel), end="")
        return 1 if rel["totais"]["erros"] else 0
    print("comando desconhecido:", comando, file=sys.stderr)
    print(USO)
    return 1

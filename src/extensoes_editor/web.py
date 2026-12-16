"""Estojo de lápis aberto: cada categoria da nota é um lápis de cor,
comprimento proporcional à nota; o zíper do estojo guarda os achados."""
import html
import json

from .core import DEMO_ARQUIVOS, DEMO_MANIFESTO, relatorio_demo

_CORES = {"identidade": "#e63946", "comandos": "#f4a261", "ativacao": "#2a9d8f",
          "configuracao": "#4361ee", "pacote": "#9b5de5"}
_ROTULOS = {"identidade": "identidade", "comandos": "comandos", "ativacao": "ativação",
            "configuracao": "configuração", "pacote": "pacote"}


def pagina_html() -> str:
    rel = relatorio_demo()
    lapis = "".join(
        f'<div class="lapis"><span class="rotulo">{_ROTULOS[cat]}</span>'
        f'<span class="corpo" style="width:{60 + nota * 4.2:.0f}px;background:{_CORES[cat]}"></span>'
        f'<span class="ponta"></span><span class="grafite"></span><b>{nota}</b></div>'
        for cat, nota in rel["notas"].items())
    selo = {"erro": "✗", "aviso": "!", "info": "·"}
    achados = "".join(
        f'<li class="{a["severidade"]}">{selo[a["severidade"]]} '
        f'<small>[{_ROTULOS[a["categoria"]]}]</small> {html.escape(a["mensagem"])}</li>'
        for a in rel["achados"])
    exemplo = html.escape(json.dumps(
        {"manifesto": DEMO_MANIFESTO, "arquivos": DEMO_ARQUIVOS},
        ensure_ascii=False, indent=2))
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 794 — Extensões de Editor</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f7ead9;color:#3a2c1e;font-family:Verdana,Geneva,sans-serif}}
.mesa{{max-width:1040px;margin:0 auto;padding:28px 16px 46px}}
h1{{margin:0;font-size:32px}}.sub{{color:#8a7358}}
.estojo{{background:#b5541e;border-radius:28px;padding:16px;margin:26px 0 10px;box-shadow:0 10px 0 #8a3f14}}
.estojo .forro{{background:#8a3f14;border-radius:18px;padding:22px 26px;position:relative}}
.estojo .forro::before{{content:"";position:absolute;left:14px;right:14px;top:8px;border-top:4px dashed #d98e4a}}
.lapis{{display:flex;align-items:center;gap:0;margin:13px 0}}
.lapis .rotulo{{width:118px;text-align:right;padding-right:14px;color:#f7ead9;font-family:'Courier New',monospace;font-size:13px}}
.lapis .corpo{{display:block;height:20px;border-radius:4px 0 0 4px;box-shadow:inset 0 -6px 0 rgba(0,0,0,.18);position:relative}}
.lapis .corpo::before{{content:"";position:absolute;left:0;top:0;width:16px;height:20px;background:#e8a2b4;border-radius:4px 0 0 4px}}
.lapis .ponta{{width:0;height:0;border-top:10px solid transparent;border-bottom:10px solid transparent;border-left:34px solid #f3d9b0}}
.lapis .grafite{{width:0;height:0;border-top:4px solid transparent;border-bottom:4px solid transparent;border-left:13px solid #333;margin-left:-13px}}
.lapis b{{color:#f7ead9;margin-left:16px;font-family:'Courier New',monospace}}
.painel{{background:#fffaf0;border:1px solid #e5d3b3;border-radius:12px;padding:18px 24px;margin:18px 0}}
ul{{line-height:1.8;padding-left:18px}}li.erro{{color:#b3261e}}li.aviso{{color:#b3541e}}li.info{{color:#8a7358}}
textarea{{width:100%;min-height:190px;background:#fffdf6;border:1px solid #d9c49a;font-family:monospace;font-size:12px;padding:10px;border-radius:8px}}
button{{background:#b5541e;color:#fff;border:0;padding:11px 22px;font-size:15px;border-radius:22px;cursor:pointer}}
pre{{background:#3a2c1e;color:#f7ead9;padding:14px;overflow-x:auto;border-radius:8px;font-size:12.5px;white-space:pre-wrap}}
footer{{text-align:center;color:#8a7358;font-size:13px}}
</style></head><body><div class="mesa">
<h1>ARA 794 · Extensões de Editor</h1>
<p class="sub">VS Code e afins: o manifesto da sua extensão conferido lápis a lápis — identidade, comandos, ativação, configuração e pacote. Nada é instalado nem publicado; tudo fica na máquina.</p>
<div class="estojo"><div class="forro">{lapis}</div></div>
<section class="painel"><h2>Demo: {html.escape(rel['id'])} v{html.escape(rel['versao'])} — nota {rel['nota']}/100</h2>
<p>{rel['totais']['comandos']} comandos · {rel['totais']['configuracoes']} configurações ·
<b>{rel['totais']['erros']} erros</b> · {rel['totais']['avisos']} avisos · {rel['totais']['infos']} infos</p>
<ul>{achados}</ul>
<p><b>Veredito:</b> {html.escape(rel['veredito'])}</p></section>
<section class="painel"><h2>Abra o seu estojo</h2>
<p>Cole o JSON com <code>manifesto</code> (o package.json da extensão) e, se quiser, <code>arquivos</code> do pacote:</p>
<textarea id="entrada">{exemplo}</textarea>
<p><button id="btn">Conferir os lápis</button> <span id="resumo"></span></p>
<pre id="saida">Os achados aparecem aqui.</pre></section>
<footer>ARA 794 · porta 7940 · só 127.0.0.1</footer></div>
<script>
document.getElementById('btn').onclick=async()=>{{
 let dados; try{{ dados=JSON.parse(document.getElementById('entrada').value); }}
 catch(e){{ document.getElementById('saida').textContent='JSON inválido: '+e.message; return; }}
 const r=await fetch('/api/validar',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(dados)}});
 const d=await r.json();
 document.getElementById('resumo').textContent=d.id+' — nota '+d.nota+'/100';
 document.getElementById('saida').textContent=
   d.achados.map(a=>'['+a.severidade+'] '+a.categoria+': '+a.mensagem).join('\\n')+
   '\\nVeredito: '+d.veredito;
}};
</script></body></html>"""

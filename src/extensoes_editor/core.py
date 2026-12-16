"""ARA 794 — Extensões de Editor: validação de manifesto estilo VS Code.

Confere identidade (name/publisher/version/engines), comandos contribuídos,
eventos de ativação, keybindings/menus que referenciam comandos, esquema de
configuração e o pacote (.vsix) — com nota por categoria e achados com
severidade. Tudo local, só biblioteca padrão, nada é instalado nem publicado.
"""
import re

CATEGORIAS_CONHECIDAS = {
    "Programming Languages", "Snippets", "Linters", "Debuggers", "Formatters",
    "Themes", "Keymaps", "SCM Providers", "Other", "Extension Packs",
    "Language Packs", "Data Science", "Machine Learning", "Visualization",
    "Notebooks", "Education", "Testing",
}
ATIVACOES_PREFIXOS = ("onLanguage:", "onCommand:", "onDebug", "onFileSystem:",
                      "onView:", "onUri", "onWebviewPanel:", "onCustomEditor:",
                      "onNotebook:", "onAuthenticationRequest:", "workspaceContains:")
TIPOS_CONFIG = {"string", "number", "boolean", "array", "object", "integer", "null"}


def _semver(v):
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?", str(v or "").strip())
    return tuple(int(x) for x in m.groups()[:3]) if m else None


def _engines_ok(faixa):
    """Aceita ^1.85.0, >=1.80.0, 1.85.x, * — devolve (ok, motivo)."""
    f = str(faixa or "").strip()
    if not f:
        return False, "engines.vscode ausente: o editor não sabe se a extensão roda nele"
    if f == "*":
        return True, "engines.vscode '*': roda em qualquer versão (frouxo, mas válido)"
    m = re.fullmatch(r"[\^~>=]*(\d+)\.(\d+)\.(\d+)", f)
    if m:
        return True, f"engines.vscode '{f}'"
    if re.fullmatch(r"\d+\.\d+\.x", f):
        return True, f"engines.vscode '{f}'"
    return False, f"engines.vscode '{f}' não é uma faixa reconhecida (use ^1.85.0)"


def validar_extensao(manifesto, arquivos=None):
    """manifesto: dict do package.json; arquivos: lista opcional de caminhos
    que iriam no pacote (para conferir main/icon e peso)."""
    m = manifesto or {}
    achados = []  # {categoria, severidade, mensagem}
    notas = {"identidade": 100, "comandos": 100, "ativacao": 100,
             "configuracao": 100, "pacote": 100}

    def aponta(cat, sev, msg, desconto):
        achados.append({"categoria": cat, "severidade": sev, "mensagem": msg})
        notas[cat] = max(0, notas[cat] - desconto)

    # --- identidade -------------------------------------------------------
    nome = str(m.get("name", ""))
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", nome):
        aponta("identidade", "erro",
               f"name '{nome or '(vazio)'}' inválido: use minúsculas, dígitos e hífens", 40)
    publisher = str(m.get("publisher", ""))
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", publisher):
        aponta("identidade", "erro",
               "publisher ausente/inválido: sem ele não há id único nem publicação", 30)
    if not _semver(m.get("version")):
        aponta("identidade", "erro",
               f"version '{m.get('version', '')}' não é semver (x.y.z)", 30)
    ok, motivo = _engines_ok((m.get("engines") or {}).get("vscode"))
    if not ok:
        aponta("identidade", "erro", motivo, 30)
    if not str(m.get("displayName", "")).strip():
        aponta("identidade", "aviso", "displayName ausente: a loja mostra o name cru", 10)
    if len(str(m.get("description", "")).strip()) < 10:
        aponta("identidade", "aviso", "description curta/ausente: ninguém entende o que a extensão faz", 10)
    for cat in m.get("categories") or []:
        if cat not in CATEGORIAS_CONHECIDAS:
            aponta("identidade", "aviso", f"categoria desconhecida: {cat}", 5)
    if not (m.get("categories") or []):
        aponta("identidade", "aviso", "sem categories: difícil de achar na loja", 5)

    # --- comandos ---------------------------------------------------------
    contributes = m.get("contributes") or {}
    comandos = contributes.get("commands") or []
    ids = []
    for c in comandos:
        cid = str(c.get("command", ""))
        ids.append(cid)
        if not re.fullmatch(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)+", cid):
            aponta("comandos", "erro", f"comando '{cid or '(vazio)'}' sem namespace (use extensao.acao)", 20)
        elif nome and not cid.startswith(nome + ".") and not cid.startswith(nome.replace("-", "") + "."):
            aponta("comandos", "aviso",
                   f"comando '{cid}' fora do namespace da extensão ('{nome}.')", 8)
        if not str(c.get("title", "")).strip():
            aponta("comandos", "erro", f"comando '{cid}' sem title: some da paleta de comandos", 20)
    for cid in sorted({i for i in ids if ids.count(i) > 1}):
        aponta("comandos", "erro", f"comando duplicado: {cid}", 20)
    declarados = set(ids)

    # referências: menus e keybindings precisam apontar para comando real
    for menu, itens in (contributes.get("menus") or {}).items():
        for item in itens or []:
            cmd = str(item.get("command", ""))
            if cmd and cmd not in declarados:
                aponta("comandos", "erro",
                       f"menu '{menu}' referencia comando não declarado: {cmd}", 15)
    teclas_vistas = {}
    for kb in contributes.get("keybindings") or []:
        cmd = str(kb.get("command", ""))
        tecla = str(kb.get("key", "")).lower()
        if cmd and cmd not in declarados:
            aponta("comandos", "erro", f"keybinding referencia comando não declarado: {cmd}", 15)
        if tecla:
            if tecla in teclas_vistas and teclas_vistas[tecla] != cmd:
                aponta("comandos", "aviso",
                       f"tecla '{tecla}' disputada por {teclas_vistas[tecla]} e {cmd}", 10)
            teclas_vistas[tecla] = cmd

    # --- ativação ---------------------------------------------------------
    eventos = [str(e) for e in (m.get("activationEvents") or [])]
    for e in eventos:
        if e == "*":
            aponta("ativacao", "aviso",
                   "activationEvents '*': ativa sempre e atrasa a abertura do editor", 25)
        elif e == "onStartupFinished":
            aponta("ativacao", "info", "onStartupFinished: ativa depois da abertura (aceitável)", 5)
        elif not e.startswith(ATIVACOES_PREFIXOS):
            aponta("ativacao", "erro", f"evento de ativação desconhecido: {e}", 15)
        elif e.startswith("onCommand:") and e.split(":", 1)[1] not in declarados:
            aponta("ativacao", "erro",
                   f"onCommand para comando não declarado: {e.split(':', 1)[1]}", 15)
    if comandos and not eventos:
        # editores modernos geram onCommand automaticamente
        achados.append({"categoria": "ativacao", "severidade": "info",
                        "mensagem": "sem activationEvents: o editor gera onCommand para cada comando (preguiçoso e bom)"})
    if not comandos and not eventos:
        aponta("ativacao", "aviso", "nada ativa a extensão: sem comandos e sem activationEvents", 20)

    # --- configuração -----------------------------------------------------
    props = ((contributes.get("configuration") or {}).get("properties") or {})
    for chave, esquema in props.items():
        if nome and not chave.startswith(nome + "."):
            aponta("configuracao", "aviso",
                   f"configuração '{chave}' fora do namespace '{nome}.'", 8)
        tipo = esquema.get("type")
        if tipo not in TIPOS_CONFIG:
            aponta("configuracao", "erro",
                   f"configuração '{chave}' com type inválido: {tipo!r}", 15)
        elif "default" in esquema:
            padrao = esquema["default"]
            confere = {"string": str, "boolean": bool, "array": list, "object": dict,
                       "number": (int, float), "integer": int}.get(tipo)
            if confere and not isinstance(padrao, confere) or (tipo != "boolean" and isinstance(padrao, bool)):
                aponta("configuracao", "erro",
                       f"default de '{chave}' não bate com type {tipo}: {padrao!r}", 15)
        if not str(esquema.get("description", "")).strip():
            aponta("configuracao", "aviso", f"configuração '{chave}' sem description", 5)

    # --- pacote -----------------------------------------------------------
    main = str(m.get("main", ""))
    if comandos or eventos:
        if not main:
            aponta("pacote", "erro", "sem 'main': o editor não sabe onde a extensão começa", 30)
        elif not main.endswith((".js", ".cjs", ".mjs")):
            aponta("pacote", "aviso", f"main '{main}' não termina em .js/.cjs/.mjs", 10)
    if arquivos is not None:
        def sem_ponto(caminho):
            return caminho[2:] if caminho.startswith("./") else caminho
        conjunto = {sem_ponto(str(a)) for a in arquivos}
        if main and sem_ponto(main) not in conjunto:
            aponta("pacote", "erro", f"main '{main}' não está nos arquivos do pacote", 25)
        icone = str(m.get("icon", ""))
        if icone and sem_ponto(icone) not in conjunto:
            aponta("pacote", "erro", f"icon '{icone}' não está nos arquivos do pacote", 15)
        lixo = [a for a in conjunto if a.startswith(("node_modules/.cache", ".git/", "tests/", "test/"))
                or a.endswith((".map", ".tsbuildinfo"))]
        if lixo:
            aponta("pacote", "aviso",
                   f"{len(lixo)} arquivo(s) provavelmente fora do .vsix (use .vscodeignore): "
                   + ", ".join(sorted(lixo)[:3]), 10)
    if not m.get("icon"):
        aponta("pacote", "aviso", "sem icon: a loja mostra um quebra-cabeça genérico", 8)
    if not (m.get("repository") or {}).get("url") if isinstance(m.get("repository"), dict) else not m.get("repository"):
        aponta("pacote", "info", "sem repository: usuários não acham o código-fonte", 3)
    for dep in m.get("extensionDependencies") or []:
        if not re.fullmatch(r"[A-Za-z0-9-]+\.[A-Za-z0-9-]+", str(dep)):
            aponta("pacote", "erro", f"extensionDependency malformada: {dep} (use publisher.nome)", 10)

    nota = round(sum(notas.values()) / len(notas))
    erros = sum(1 for a in achados if a["severidade"] == "erro")
    avisos = sum(1 for a in achados if a["severidade"] == "aviso")
    veredito = ("pronta para empacotar" if erros == 0 and nota >= 85 else
                "empacota, mas merece uma lapidada" if erros == 0 else
                "não empacote ainda: corrija os erros")
    return {
        "id": f"{publisher}.{nome}" if publisher and nome else (nome or "(sem id)"),
        "nome": m.get("displayName") or nome or "(sem nome)",
        "versao": str(m.get("version", "?")),
        "comandos": sorted(declarados),
        "eventos_ativacao": eventos,
        "notas": notas,
        "nota": nota,
        "achados": achados,
        "totais": {"erros": erros, "avisos": avisos,
                   "infos": sum(1 for a in achados if a["severidade"] == "info"),
                   "comandos": len(comandos), "configuracoes": len(props)},
        "veredito": veredito,
    }


DEMO_MANIFESTO = {
    "name": "lapis-magico",
    "displayName": "Lápis Mágico",
    "description": "Rabiscos viram código.",
    "version": "1.2",
    "publisher": "estudio-exemplo",
    "engines": {"vscode": "^1.85.0"},
    "categories": ["Formatters", "Magia"],
    "main": "./out/extension.js",
    "activationEvents": ["*", "onCommand:lapis-magico.apagar"],
    "contributes": {
        "commands": [
            {"command": "lapis-magico.desenhar", "title": "Lápis Mágico: Desenhar"},
            {"command": "lapis-magico.desenhar", "title": "Lápis Mágico: Desenhar de novo"},
            {"command": "outra-extensao.roubar", "title": ""},
        ],
        "keybindings": [
            {"command": "lapis-magico.desenhar", "key": "ctrl+alt+d"},
            {"command": "lapis-magico.fantasma", "key": "ctrl+alt+d"},
        ],
        "menus": {"editor/title": [{"command": "lapis-magico.inexistente"}]},
        "configuration": {"properties": {
            "lapis-magico.espessura": {"type": "number", "default": "grossa"},
            "corDoTraco": {"type": "string", "default": "#333333",
                           "description": "Cor do traço"},
        }},
    },
    "extensionDependencies": ["sem-ponto"],
}
DEMO_ARQUIVOS = ["package.json", "README.md", "out/extension.js",
                 "images/icone.png", "tests/extension.test.js",
                 "out/extension.js.map", ".git/config"]


def relatorio_demo():
    return validar_extensao(DEMO_MANIFESTO, DEMO_ARQUIVOS)


def grafico_svg():
    """Estojo aberto: um lápis por categoria, comprimento = nota."""
    rel = relatorio_demo()
    cores = {"identidade": "#e63946", "comandos": "#f4a261", "ativacao": "#2a9d8f",
             "configuracao": "#4361ee", "pacote": "#9b5de5"}
    rotulos = {"identidade": "identidade", "comandos": "comandos", "ativacao": "ativação",
               "configuracao": "configuração", "pacote": "pacote"}
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="400" viewBox="0 0 760 400">',
        '<rect width="760" height="400" fill="#f7ead9"/>',
        '<text x="28" y="40" font-family="monospace" font-size="20" fill="#3a2c1e">ARA 794 — estojo da extensão (demo)</text>',
        f'<text x="28" y="64" font-family="monospace" font-size="13" fill="#8a7358">{rel["id"]} · nota {rel["nota"]}/100 · {rel["totais"]["erros"]} erros · {rel["totais"]["avisos"]} avisos</text>',
        '<rect x="28" y="92" width="704" height="252" rx="26" fill="#b5541e"/>',
        '<rect x="44" y="108" width="672" height="220" rx="18" fill="#8a3f14"/>',
    ]
    for i, (cat, nota) in enumerate(rel["notas"].items()):
        y = 132 + i * 42
        comp = round(60 + nota / 100 * 420)
        cor = cores[cat]
        partes.append(f'<rect x="150" y="{y}" width="{comp}" height="20" rx="4" fill="{cor}"/>')
        partes.append(f'<polygon points="{150 + comp},{y} {150 + comp + 34},{y + 10} {150 + comp},{y + 20}" fill="#f3d9b0"/>')
        partes.append(f'<polygon points="{150 + comp + 22},{y + 4} {150 + comp + 34},{y + 10} {150 + comp + 22},{y + 16}" fill="#333"/>')
        partes.append(f'<rect x="150" y="{y}" width="16" height="20" fill="#e8a2b4"/>')
        partes.append(f'<text x="140" y="{y + 15}" text-anchor="end" font-family="monospace" font-size="13" fill="#f7ead9">{rotulos[cat]}</text>')
        partes.append(f'<text x="{150 + comp + 48}" y="{y + 15}" font-family="monospace" font-size="14" fill="#f7ead9">{nota}</text>')
    partes.append(f'<text x="28" y="378" font-family="monospace" font-size="13" fill="#8a7358">veredito: {rel["veredito"]}</text>')
    partes.append("</svg>")
    partes.append("")
    return "\n".join(partes)


def resumo_texto(rel):
    linhas = [
        f"Extensão: {rel['id']} ({rel['nome']}) v{rel['versao']}",
        f"Nota: {rel['nota']}/100 — " + " · ".join(f"{k} {v}" for k, v in rel["notas"].items()),
        f"Comandos: {rel['totais']['comandos']} · configurações: {rel['totais']['configuracoes']} · "
        f"erros {rel['totais']['erros']} · avisos {rel['totais']['avisos']} · infos {rel['totais']['infos']}",
    ]
    selo = {"erro": "✗", "aviso": "!", "info": "·"}
    for a in rel["achados"]:
        linhas.append(f"  {selo[a['severidade']]} [{a['categoria']}] {a['mensagem']}")
    linhas.append(f"Veredito: {rel['veredito']}")
    return "\n".join(linhas) + "\n"

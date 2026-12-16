import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from extensoes_editor.core import (  # noqa: E402
    DEMO_ARQUIVOS, DEMO_MANIFESTO, grafico_svg, relatorio_demo, validar_extensao,
)
from extensoes_editor.server import criar_servidor  # noqa: E402

BOA = {
    "name": "regua-certa", "displayName": "Régua Certa",
    "description": "Mede tudo com precisão de milímetro.",
    "version": "2.0.1", "publisher": "estudio-exemplo",
    "engines": {"vscode": "^1.85.0"}, "categories": ["Formatters"],
    "main": "./out/extension.js", "icon": "images/icone.png",
    "repository": {"url": "https://exemplo.invalid/regua-certa"},
    "contributes": {
        "commands": [{"command": "regua-certa.medir", "title": "Régua Certa: Medir"}],
        "keybindings": [{"command": "regua-certa.medir", "key": "ctrl+alt+m"}],
        "configuration": {"properties": {
            "regua-certa.unidade": {"type": "string", "default": "cm",
                                    "description": "Unidade de medida"}}},
    },
}


class TestDemo(unittest.TestCase):
    def test_demo_notas_e_totais(self):
        rel = relatorio_demo()
        self.assertEqual(rel["id"], "estudio-exemplo.lapis-magico")
        self.assertEqual(rel["nota"], 56)
        self.assertEqual(rel["notas"], {"identidade": 65, "comandos": 12,
                                        "ativacao": 60, "configuracao": 72, "pacote": 69})
        self.assertEqual(rel["totais"]["erros"], 8)
        self.assertEqual(rel["totais"]["avisos"], 8)
        self.assertIn("não empacote", rel["veredito"])

    def test_exemplo_igual_a_demo(self):
        caminho = os.path.join(os.path.dirname(__file__), "..", "exemplo", "extensao.json")
        with open(caminho, encoding="utf-8") as f:
            exemplo = json.load(f)
        self.assertEqual(exemplo["manifesto"], DEMO_MANIFESTO)
        self.assertEqual(exemplo["arquivos"], DEMO_ARQUIVOS)

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("estojo da extensão", grafico_svg())


class TestValidacao(unittest.TestCase):
    def test_extensao_boa_nota_alta(self):
        rel = validar_extensao(BOA, ["package.json", "out/extension.js", "images/icone.png"])
        self.assertEqual(rel["totais"]["erros"], 0)
        self.assertGreaterEqual(rel["nota"], 95)
        self.assertEqual(rel["veredito"], "pronta para empacotar")

    def test_identidade_quebrada(self):
        rel = validar_extensao({"name": "Nome Ruim!", "version": "x"})
        msgs = " ".join(a["mensagem"] for a in rel["achados"])
        self.assertIn("name", msgs)
        self.assertIn("publisher", msgs)
        self.assertIn("semver", msgs)
        self.assertIn("engines.vscode ausente", msgs)

    def test_referencias_e_ativacao(self):
        m = dict(BOA)
        m["activationEvents"] = ["onCommand:regua-certa.fantasma", "quandoDer"]
        m["contributes"] = {"commands": [{"command": "regua-certa.medir", "title": "Medir"}],
                            "menus": {"editor/title": [{"command": "regua-certa.sumiu"}]}}
        rel = validar_extensao(m)
        msgs = " ".join(a["mensagem"] for a in rel["achados"])
        self.assertIn("onCommand para comando não declarado", msgs)
        self.assertIn("evento de ativação desconhecido", msgs)
        self.assertIn("menu 'editor/title' referencia comando não declarado", msgs)

    def test_configuracao_e_pacote(self):
        m = json.loads(json.dumps(BOA))
        m["contributes"]["configuration"]["properties"]["regua-certa.ativo"] = {
            "type": "boolean", "default": "sim", "description": "Liga"}
        rel = validar_extensao(m, ["package.json"])  # main e icon fora do pacote
        msgs = " ".join(a["mensagem"] for a in rel["achados"])
        self.assertIn("não bate com type boolean", msgs)
        self.assertIn("main './out/extension.js' não está nos arquivos", msgs)
        self.assertIn("icon 'images/icone.png' não está nos arquivos", msgs)


class TestServidor(unittest.TestCase):
    def test_health_demo_validar_e_pagina(self):
        srv = criar_servidor(0)
        porta = srv.server_address[1]
        fio = threading.Thread(target=srv.serve_forever, daemon=True)
        fio.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/health") as r:
                health = json.load(r)
            self.assertEqual(health["agente"], "ara794")
            self.assertEqual(health["porta"], 7940)
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/demo") as r:
                self.assertEqual(json.load(r)["nota"], 56)
            corpo = json.dumps({"manifesto": BOA}).encode()
            req = urllib.request.Request(f"http://127.0.0.1:{porta}/api/validar",
                                         data=corpo, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertEqual(json.load(r)["totais"]["erros"], 0)
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/") as r:
                pagina = r.read().decode()
            self.assertIn("Extensões de Editor", pagina)
            self.assertIn("estojo", pagina)
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()

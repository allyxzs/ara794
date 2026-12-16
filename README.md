<p align="center"><img src="assets/demo.gif" alt="ARA 794 — lápis do estojo sendo apontados um a um" width="820"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 794: estojo de lápis aberto" width="150"></p>

# ARA 794 · Extensões de Editor

> **O manifesto da sua extensão conferido lápis a lápis, antes de empacotar.**

Validador local e privado, em Python (só biblioteca padrão), para
manifestos de extensão estilo VS Code (o `package.json`): identidade,
comandos contribuídos, eventos de ativação, keybindings e menus que
referenciam comandos, esquema de configuração e o conteúdo do pacote
`.vsix` — com **nota por categoria**, achados com severidade e um veredito
de empacotamento. Nada é instalado, publicado ou enviado: é a conferência
do estojo antes de fechar o zíper.

## O que ele confere

- **Identidade**: `name` em minúsculas com hífens, `publisher`, `version`
  semver, faixa `engines.vscode`, `displayName`, `description` e
  `categories` conhecidas da loja.
- **Comandos**: namespace `extensao.acao`, `title` obrigatório, duplicados,
  e referências de `menus`/`keybindings` apontando para comandos reais;
  teclas disputadas por dois comandos.
- **Ativação**: `*` (ativa sempre, atrasa o editor), eventos desconhecidos,
  `onCommand:` para comando não declarado — e o caso preguiçoso e bom, sem
  `activationEvents`, em que o editor gera os `onCommand` sozinho.
- **Configuração**: namespace das chaves, `type` válido, `default` que
  bate com o tipo, `description` presente.
- **Pacote**: `main` presente e dentro dos arquivos, `icon` existente,
  lixo que deveria ficar fora do `.vsix` (`.git/`, testes, `.map` —
  candidatos ao `.vscodeignore`), `repository` e
  `extensionDependencies` no formato `publisher.nome`.

## Demo conferida

`./bin/ara794 demo` (manifesto fictício fixo, idêntico a
[`exemplo/extensao.json`](exemplo/extensao.json) — uma extensão cheia de
problemas de propósito):

```text
Extensão: estudio-exemplo.lapis-magico (Lápis Mágico) v1.2
Nota: 56/100 — identidade 65 · comandos 12 · ativacao 60 · configuracao 72 · pacote 69
Comandos: 3 · configurações: 2 · erros 8 · avisos 8 · infos 1
  ✗ [identidade] version '1.2' não é semver (x.y.z)
  ! [identidade] categoria desconhecida: Magia
  ! [comandos] comando 'outra-extensao.roubar' fora do namespace da extensão ('lapis-magico.')
  ✗ [comandos] comando 'outra-extensao.roubar' sem title: some da paleta de comandos
  ✗ [comandos] comando duplicado: lapis-magico.desenhar
  ✗ [comandos] menu 'editor/title' referencia comando não declarado: lapis-magico.inexistente
  ✗ [comandos] keybinding referencia comando não declarado: lapis-magico.fantasma
  ! [comandos] tecla 'ctrl+alt+d' disputada por lapis-magico.desenhar e lapis-magico.fantasma
  ! [ativacao] activationEvents '*': ativa sempre e atrasa a abertura do editor
  ✗ [ativacao] onCommand para comando não declarado: lapis-magico.apagar
  ✗ [configuracao] default de 'lapis-magico.espessura' não bate com type number: 'grossa'
  ! [configuracao] configuração 'lapis-magico.espessura' sem description
  ! [configuracao] configuração 'corDoTraco' fora do namespace 'lapis-magico.'
  ! [pacote] 3 arquivo(s) provavelmente fora do .vsix (use .vscodeignore): .git/config, out/extension.js.map, tests/extension.test.js
  ! [pacote] sem icon: a loja mostra um quebra-cabeça genérico
  · [pacote] sem repository: usuários não acham o código-fonte
  ✗ [pacote] extensionDependency malformada: sem-ponto (use publisher.nome)
Veredito: não empacote ainda: corrija os erros
```

<p align="center"><img src="assets/print.png" alt="Print do estojo com um lápis por categoria" width="820"></p>

<p align="center"><img src="assets/grafico.svg" alt="Gráfico do estojo: nota de cada categoria" width="760"></p>

## Como rodar

Python 3.10+, sem instalar nada:

```sh
./bin/ara794 demo                        # validação determinística do exemplo
./bin/ara794 validar exemplo/extensao.json
./bin/ara794 validar meu.json --json     # relatório em JSON
./bin/ara794 grafico assets/grafico.svg
./bin/ara794 serve                       # http://127.0.0.1:7940
make test                                # unittest
make check                               # testes + gráfico byte a byte + demo
```

A entrada é um JSON com `manifesto` (o conteúdo do `package.json`) e,
opcionalmente, `arquivos` (caminhos que iriam no pacote) — veja
[`exemplo/extensao.json`](exemplo/extensao.json). Também aceita o manifesto
direto, sem o envelope. `validar` sai com código 1 se houver erro (útil em
CI local, antes do `vsce package`).

## API local

Servidor só em `127.0.0.1:7940`, sem rede externa:

| Rota | O que faz |
| --- | --- |
| `GET /` | o estojo de lápis interativo |
| `GET /api/health` | `{"ok":true,"agente":"ara794","porta":7940}` |
| `GET /api/demo` | relatório da demo em JSON |
| `POST /api/validar` | corpo `{"manifesto":{...},"arquivos":[...]}`; devolve notas e achados |

## Testes

8 testes (`unittest`) cobrindo a demo (notas e totais exatos), extensão
bem-comportada com nota alta, identidade quebrada, referências e ativação,
configuração/pacote, determinismo do gráfico e o servidor
(health/demo/POST/página).

## Privacidade

Tudo roda na sua máquina: servidor apenas em `127.0.0.1`, nenhum dado sai,
sem contas, sem telemetria, sem CDN. O validador cobre as regras mais
comuns do manifesto estilo VS Code; ele não substitui o `vsce` nem as
regras oficiais da loja do seu editor.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).

# Mobile Design Skill for DSH

[English](README.md) | **Português (Brasil)**

[![DeepSeek Harness](https://img.shields.io/badge/DeepSeek_Harness-skill-2f6fed?style=flat-square&labelColor=111114)](#uso-no-dsh)
[![Licença: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

Adaptação comunitária da skill **mobile-design** para o **DeepSeek Harness (DSH)**. Ela dá ao agente um ponto de vista mobile-first — interação por toque, performance, convenções de plataforma, acessibilidade — e inclui um script de auditoria heurística para projetos React Native.

A skill é instalada como uma skill comum de sistema de arquivos do DSH em `<skills-dir>/mobile-design/SKILL.md`, pronta para `/mobile-design` ou para seleção automática quando um pedido corresponde à sua descrição.

> [!NOTE]
> Fork comunitário independente. As orientações de design originais e os doze documentos de referência foram preservados. Esta adaptação acrescenta orientação específica para DSH, instalador, verificação offline e correções de funcionamento do script de auditoria. A licença MIT original é mantida sem alterações — veja [Licença](#licença).

## O que a skill cobre

- **Psicologia do toque**: tamanhos de alvo (44pt iOS / 48dp Android), espaçamento, thumb zone, alternativas a gestos, hápticos e feedback de toque.
- **Convenções de plataforma**: o que unificar e o que divergir entre iOS (HIG, SF Pro) e Android (Material Design 3, Roboto), com uma matriz de decisão prática.
- **Performance**: regras de listas e animações em React Native (itens memoizados, chaves estáveis, driver nativo), higiene de rebuilds em Flutter, memória e bateria.
- **Backend mobile**: armazenamento seguro de tokens, comportamento offline e sincronização, notificações push, cache.
- **Testes e depuração**: pirâmide de testes, E2E, depuração JS vs nativa, error boundaries, higiene de logs em produção.
- **Direção**: navegação, tipografia, cor/OLED/modo escuro e árvores de decisão de framework/estado/armazenamento.
- **Disciplina de pensamento**: `mobile-design-thinking.md` força decisões baseadas em contexto em vez de padrões memorizados, com um checkpoint explícito antes de qualquer trabalho mobile.
- **Script de auditoria**: `scripts/mobile_audit.py` varre heuristicamente código React Native em busca de padrões de toque, performance, navegação, tipografia, cor, plataforma, segurança, testes e depuração.

## Instalação

Requisitos:

- **Python 3** (3.10+ recomendado; apenas biblioteca padrão) para o instalador, o verificador e o script de auditoria.
- **DSH** com o provedor padrão de skills em sistema de arquivos habilitado.
- **Git** apenas para clonar o repositório — ou copie a pasta como ZIP.

Clone o repositório e entre na pasta (ou use uma cópia extraída do ZIP):

```powershell
git clone https://github.com/Miguel156/Mobile-Design-Skill-for-DSH.git
cd Mobile-Design-Skill-for-DSH
```

Depois execute o instalador a partir da raiz do projeto:

### Windows (PowerShell)

```powershell
python dsh\install.py
```

### macOS / Linux

```bash
python3 dsh/install.py
```

O instalador grava em `$DSH_SKILLS_DIR`, se definido; caso contrário, em `<DSH_HOME>/skills`; caso contrário, em `~/.dsh/skills` (`%USERPROFILE%\.dsh\skills` no Windows). Ele substitui apenas `mobile-design` e não toca nas outras skills.

Opções:

```text
--project            instala em <diretório-atual>/.dsh/skills
--dest <dir>         diretório de skills de destino explícito
--dry-run            mostra o plano sem gravar arquivos
```

Depois da instalação, o DSH observa as raízes de skills e atualiza o catálogo sem reiniciar. Nesta verificação, o DSH `0.3.0-rc.2` (Desktop Next `2.0.28-next`) listou `mobile-design` no catálogo ao vivo e a carregou pelo `skill` tool com a base directory `C:\Users\migue\.dsh\skills\mobile-design`.

## Uso no DSH

Invoque explicitamente:

```text
/mobile-design
```

Ou descreva uma tarefa mobile naturalmente; o DSH seleciona skills compatíveis a partir do catálogo:

```text
Revise esta tela de checkout em React Native para acessibilidade de toque, performance de listas e convenções iOS/Android.
Projete uma tela de pedidos para um app React Native (iOS e Android) com a ação principal na thumb zone.
```

O DSH carrega o corpo da skill pelo `skill` tool e informa a base directory da skill. O `SKILL.md` adaptado instrui o agente a resolver referências e scripts contra essa base directory, não contra a raiz do projeto, e a usar as ferramentas nativas do DSH (`read`, `glob`, `grep`, `bash`, ferramentas de edição de arquivo e `ask_user_question` quando disponível). O campo `allowed-tools` do upstream foi removido de propósito: o DSH não tem lista equivalente de pré-aprovação, e as ferramentas disponíveis dependem da sessão/preset.

### Executando o script de auditoria diretamente

PowerShell (instalado globalmente):

```powershell
python "$HOME\.dsh\skills\mobile-design\scripts\mobile_audit.py" "C:\caminho\para\react-native-app" --json
```

macOS / Linux:

```bash
python3 "$HOME/.dsh/skills/mobile-design/scripts/mobile_audit.py" "$HOME/projects/meu-app" --json
```

Use `py` ou `python` em vez de `python3` se esse for o seu comando Python 3 no Windows. Sem `--json` o script imprime um relatório legível. Códigos de saída: `0` nenhum problema crítico encontrado, `1` problemas críticos encontrados ou uso inválido, `2` caminho não encontrado.

**O que a auditoria automatizada cobre e o que não cobre:**

- É uma heurística estática, baseada em regex, para arquivos **React Native** (`.tsx`, `.ts`, `.jsx`, `.js`).
- **Arquivos Flutter/Dart são ignorados** e contados à parte (`flutter_files_skipped`); eles não são julgados por regras de React Native. Revise código Flutter manualmente com as referências.
- **Arquivos nativos Swift/Kotlin não são analisados**; o script percorre fontes sem as pastas `ios`/`android`.
- Achados são pistas para verificação manual, nunca prova de conformidade de acessibilidade ou performance. Verifique no código e, quando a sessão permitir, em um app em execução ou dispositivo.

## O que foi adaptado para o DSH

| Área | Mudança |
| --- | --- |
| `description` | Ampliada com gatilhos explícitos de uso (projetar, construir, revisar, depurar; React Native, Flutter, nativo, iOS, Android; script de auditoria heurística) e uma frase em português (Brasil) para descoberta em pt-BR. |
| `name` / `license` | Mantido `mobile-design`; adicionado `license: Complete terms in LICENSE.txt` apontando para o texto MIT preservado. |
| `allowed-tools` | Removido o campo de Claude Code (`Read, Glob, Grep, Bash`). O DSH não o lê e não tem lista equivalente de pré-aprovação; as ferramentas vêm da sessão. |
| `Working in DSH` | Nova seção explicando a base directory retornada pelo `skill` tool, a invocação do script por caminho absoluto, ferramentas nativas, escopo heurístico e idioma. |
| Uso do script | Documentado `python "<skill-base>/scripts/mobile_audit.py" "<projeto>"`, `python3` no macOS/Linux, `--json`, códigos de saída, e que achados são heurísticas, não prova de validação. |
| Leitura das referências | Core-first e por tópico: ler `mobile-design-thinking.md`, `touch-psychology.md` e o(s) arquivo(s) da plataforma-alvo; ler performance antes de trabalho de renderização/listas/animação e os demais arquivos quando a tarefa tocar o tópico — em vez de sempre carregar os dez documentos. |
| Perguntas de esclarecimento | Inspecionar primeiro o projeto e as respostas já dadas pelo usuário; perguntar só o que falta, em um único lote, usando `ask_user_question` quando disponível ou perguntando diretamente caso contrário; declarar premissas e continuar quando o usuário já autorizou o trabalho ou não há resposta interativa possível. |
| Correção do script de auditoria | Veja a lista abaixo. |
| Aviso de modificação | Aviso destacado de adaptação para DSH no topo do `SKILL.md`; originais intocados permanecem em `upstream/`. |
| Empacotamento | Adicionados `dsh/install.py`, `dsh/verify.py` (96 checagens offline), READMEs bilíngues, `LICENSE` e `NOTICE`. |

### Correções em `scripts/mobile_audit.py`

O script upstream é mantido intocado em `upstream/scripts/mobile_audit.py`. A cópia instalada é um fork documentado que corrige bugs concretos de medição:

1. **Alvos de toque**: os tamanhos são checados apenas em componentes interativos (`Pressable`, `TouchableOpacity`, `TouchableHighlight`, `TouchableWithoutFeedback`, `TouchableNativeFeedback`), pelo estilo inline ou por regras de `StyleSheet` referenciadas. Ícones decorativos de 24px, imagens e espaçadores deixam de ser falhas críticas de "touch target".
2. **`lineHeight`**: no React Native, `lineHeight` é um número absoluto em dp/px, não um multiplicador. Agora ele é pareado com o `fontSize` do mesmo objeto de estilo e comparado como razão (ex.: `24 / 16 = 1.5` passa; `30 / 14 = 2.14` é sinalizado), removendo avisos falsos de "muito alto" em valores normais em pixels.
3. **Contagem de abas**: conta elementos JSX `<*.Screen>` em vez de ocorrências de `createBottomTabNavigator`/`BottomTab`, então quatro abas não são mais reportadas como seis itens.
4. **`ScrollView` + `.map()`**: a detecção agora funciona entre linhas, então o padrão crítico é realmente encontrado quando o map dos itens está em outra linha.
5. **`allowFontScaling`**: no React Native o texto escala por padrão; só um `allowFontScaling: false` explícito (propriedade de objeto ou prop JSX) é reportado, em vez de avisar sobre todo `fontSize` fixo.
6. **Estado das abas**: removido o aviso incorreto sobre `lazy: false`; agora sinaliza `unmountOnBlur: true`, que de fato descarta o estado da aba.
7. **Flutter/Dart**: ignorado com contador explícito e nota no relatório, em vez de ser julgado por regras de regex de React Native (como recomendar Jest para um app Dart).
8. **CLI**: `--help` (saída 0), mensagem de uso clara e código de saída 2 com erro para caminho inexistente, em vez de um enganoso "0 arquivos checados, PASS".

Para manter o formato do relatório compatível, `get_report()` mantém todas as chaves do upstream e acrescenta `flutter_files_skipped`.

## Verificação

Execute as verificações offline:

```powershell
python dsh\verify.py
```

```bash
python3 dsh/verify.py
```

O verificador não faz requisições de rede nem chamadas a modelos. Suas **96 checagens** cobrem:

- integridade SHA-256 do snapshot upstream fixado (14 arquivos do componente mais a licença do repositório);
- conteúdo do payload, documentos de referência e licença MIT idênticos byte a byte, cópias upstream intocadas;
- frontmatter do `SKILL.md`, gatilhos de descoberta, aviso de adaptação DSH, títulos de orientação preservados, e que todo link markdown relativo resolve e todos os 12 arquivos de referência estão linkados;
- sintaxe e comportamento do script de auditoria em fixtures sintéticos de React Native e Flutter: detecção dos padrões críticos do upstream, todas as correções acima, códigos de saída da CLI, saída `--json` e texto;
- comportamento do instalador em diretórios temporários (`--dest`, `--project`, `--dry-run`, `DSH_SKILLS_DIR`, `DSH_HOME`, reinstalação idempotente, preservação de skills não relacionadas, validação de argumentos);
- que o bundle instalado no diretório de skills selecionado corresponde byte a byte ao payload e que o script instalado funciona.

Se você instalou no escopo de projeto, passe `--project` também para o `verify.py`, ou passe o mesmo `--dest`.

Testado neste ambiente com **DSH `0.3.0-rc.2`** (Desktop Next `2.0.28-next`), Python 3.14.7 no Windows, com atualização real do catálogo e carregamento real da skill (o `skill` tool retornou o corpo da skill e sua base directory). O payload é portátil para o DSH no macOS e Linux, onde `python3` costuma ser o nome do comando.

> A checagem ao vivo de catálogo/carregamento no DSH é uma verificação de runtime separada; o `verify.py` permanece offline e determinístico.

## Estrutura do repositório

```text
.
├── README.md                         # Inglês (principal)
├── README.pt-BR.md                   # Português (Brasil)
├── LICENSE                           # Licença MIT da adaptação
├── NOTICE                            # Atribuição e resumo das modificações
├── dsh/
│   ├── install.py                    # Instala a skill em uma raiz de skills do DSH
│   ├── verify.py                     # Verificação offline (96 checagens)
│   └── skills/
│       └── mobile-design/
│           ├── SKILL.md              # Payload adaptado da skill
│           ├── LICENSE.txt           # Licença MIT original, sem alterações
│           ├── decision-trees.md
│           ├── mobile-backend.md
│           ├── mobile-color-system.md
│           ├── mobile-debugging.md
│           ├── mobile-design-thinking.md
│           ├── mobile-navigation.md
│           ├── mobile-performance.md
│           ├── mobile-testing.md
│           ├── mobile-typography.md
│           ├── platform-android.md
│           ├── platform-ios.md
│           ├── touch-psychology.md
│           └── scripts/
│               └── mobile_audit.py   # Auditoria heurística adaptada
└── upstream/
    ├── SKILL.md                      # Skill original intocada (referência)
    ├── decision-trees.md             # ... os 12 documentos de referência originais
    ├── mobile-backend.md
    ├── mobile-color-system.md
    ├── mobile-debugging.md
    ├── mobile-design-thinking.md
    ├── mobile-navigation.md
    ├── mobile-performance.md
    ├── mobile-testing.md
    ├── mobile-typography.md
    ├── platform-android.md
    ├── platform-ios.md
    ├── touch-psychology.md
    ├── scripts/
    │   └── mobile_audit.py           # Script original intocado
    └── LICENSE.txt                   # Licença MIT do repositório de origem no commit fixado
```

## Origem e atribuição

| Item | Valor |
| --- | --- |
| Página do componente | [aitmpl.com — creative-design/mobile-design](https://www.aitmpl.com/component/skills/creative-design/mobile-design) |
| Repositório de origem | [`davila7/claude-code-templates`](https://github.com/davila7/claude-code-templates) |
| Caminho do componente | `cli-tool/components/skills/creative-design/mobile-design` |
| Commit fixado | `1deb97c72161528f6b7d84bc5117ae4be2e42735` (2026-01-25) |
| SHA-256 do `SKILL.md` original | `ec74cda5e1954572e4282c3aaa9c1c32ec743cef83c53f8aef622c00dc8f0682` |
| SHA-256 do `scripts/mobile_audit.py` original | `7d9f7b6813c8decb159462259ce09a6bc91ecfc602971c20ca3919981ac9efe6` |
| SHA-256 do `LICENSE` do repositório de origem | `15cc073ffa3a01bb7da145aeae2a842b473860d142c92485536ee9c91195a705` |
| Licença | MIT — o diretório do componente não traz arquivo de licença próprio, então vale a licença MIT da raiz do repositório. Ela é mantida sem alterações em `upstream/LICENSE.txt` e enviada no payload como `LICENSE.txt`. |

`upstream/` espelha os 14 arquivos do diretório do componente exatamente como no commit fixado, mais o `LICENSE` da raiz do repositório salvo como `LICENSE.txt`. O `SKILL.md` original e o `scripts/mobile_audit.py` original foram modificados apenas no payload DSH; todos os outros documentos do payload são idênticos byte a byte ao upstream.

## Licença

Este repositório é distribuído sob a **MIT License** — veja [`LICENSE`](LICENSE) e [`NOTICE`](NOTICE).

A skill `mobile-design` original é © 2025 Daniel (San) Ávila e distribuída sob a MIT License. Seu texto de licença é preservado sem alterações. Esta adaptação para DSH é © 2026 Miguel (GitHub: [Miguel156](https://github.com/Miguel156)), é independente e não é endossada pelos autores originais.

Ao redistribuir, mantenha o aviso de copyright e permissão, a atribuição em [`NOTICE`](NOTICE) e um aviso destacado de que os arquivos foram modificados.

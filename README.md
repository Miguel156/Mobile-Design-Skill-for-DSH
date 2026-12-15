# Mobile Design Skill for DSH

**English** | [Português (Brasil)](README.pt-BR.md)

[![DeepSeek Harness](https://img.shields.io/badge/DeepSeek_Harness-skill-2f6fed?style=flat-square&labelColor=111114)](#usage-in-dsh)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

Community adaptation of the **mobile-design** skill for **DeepSeek Harness (DSH)**. It gives the agent a mobile-first design lens — touch interaction, performance, platform conventions, accessibility — and ships a heuristic audit script for React Native projects.

The skill is installed as an ordinary filesystem DSH skill at `<skills-dir>/mobile-design/SKILL.md`, ready for `/mobile-design` or for automatic selection when a request matches its description.

> [!NOTE]
> Independent community fork. The original design guidance and the twelve reference documents are preserved. This adaptation adds DSH-specific guidance, an installer, offline verification, and correctness fixes to the audit script. The upstream MIT license is preserved unchanged — see [License](#license).

## What the skill covers

- **Touch psychology**: target sizes (44pt iOS / 48dp Android), spacing, thumb zone, gesture alternatives, haptics and touch feedback.
- **Platform conventions**: what to unify and what to diverge between iOS (HIG, SF Pro) and Android (Material Design 3, Roboto), including a practical decision matrix.
- **Performance**: React Native list and animation rules (memoized items, stable keys, native driver), Flutter rebuild hygiene, memory and battery awareness.
- **Mobile backend**: secure token storage, offline behaviour and sync, push notifications, caching.
- **Testing and debugging**: test pyramid, E2E, JS vs native debugging, error boundaries, production logging hygiene.
- **Direction**: navigation, typography, color/OLED/dark mode, and framework/state/storage decision trees.
- **Thinking discipline**: `mobile-design-thinking.md` forces context-based decisions instead of memorized defaults, with an explicit checkpoint before mobile work.
- **Audit script**: `scripts/mobile_audit.py` heuristically scans React Native source for touch, performance, navigation, typography, color, platform, security, testing and debugging patterns.

## Installation

Requirements:

- **Python 3** (3.10+ recommended; standard library only) for the installer, verifier and audit script.
- **DSH** with its default filesystem skill provider enabled.
- **Git** only if you clone the repository — or copy this folder as a ZIP.

Clone the repository and enter its folder (or use an extracted ZIP copy):

```powershell
git clone https://github.com/Miguel156/Mobile-Design-Skill-for-DSH.git
cd Mobile-Design-Skill-for-DSH
```

Then run the installer from the project root:

### Windows (PowerShell)

```powershell
python dsh\install.py
```

### macOS / Linux

```bash
python3 dsh/install.py
```

The installer writes to `$DSH_SKILLS_DIR` when set, otherwise `<DSH_HOME>/skills`, otherwise `~/.dsh/skills` (`%USERPROFILE%\.dsh\skills` on Windows). It replaces only `mobile-design` and leaves other skills untouched.

Options:

```text
--project            install into <current-directory>/.dsh/skills
--dest <dir>         explicit destination skills directory
--dry-run            show the plan without writing files
```

After installation, DSH watches the skill roots and refreshes its catalog without a restart. In this verification, DSH `0.3.0-rc.2` (Desktop Next `2.0.28-next`) listed `mobile-design` in the live catalog and loaded it through the `skill` tool with the base directory `C:\Users\migue\.dsh\skills\mobile-design`.

## Usage in DSH

Invoke explicitly:

```text
/mobile-design
```

Or just describe a mobile task naturally; DSH selects matching skills from the catalog:

```text
Review this React Native checkout screen for touch accessibility, list performance and iOS/Android convention issues.
Projete uma tela de pedidos para um app React Native (iOS e Android) com a ação principal na thumb zone.
```

DSH loads the skill body through its `skill` tool and reports the skill base directory. The adapted `SKILL.md` tells the agent to resolve references and scripts against that base directory, not the project root, and to use DSH's native tools (`read`, `glob`, `grep`, `bash`, file-editing tools, `ask_user_question` when available). The upstream `allowed-tools` field is intentionally gone: DSH has no equivalent allow-list, and available tools depend on the session/preset.

### Running the audit script directly

PowerShell (installed globally):

```powershell
python "$HOME\.dsh\skills\mobile-design\scripts\mobile_audit.py" "C:\path\to\react-native-app" --json
```

macOS / Linux:

```bash
python3 "$HOME/.dsh/skills/mobile-design/scripts/mobile_audit.py" "$HOME/projects/my-app" --json
```

Use `py` or `python` instead of `python3` if that is your Python 3 command on Windows. Without `--json` the script prints a readable report. Exit codes: `0` no critical issues found, `1` critical issues found or bad usage, `2` path not found.

**What the automated audit does and does not cover:**

- It is a static, regex-based heuristic for **React Native** files (`.tsx`, `.ts`, `.jsx`, `.js`).
- **Flutter/Dart files are skipped** and counted separately (`flutter_files_skipped`); they are not scored with React Native rules. Review Flutter code manually against the references.
- **Native Swift/Kotlin files are not analyzed**; the script walks source files without the `ios`/`android` folders.
- Findings are leads for manual verification, never proof of accessibility or performance compliance. Verify in code and, when the session allows, on a running app or device.

## What was adapted for DSH

| Area | Change |
| --- | --- |
| `description` | Expanded with explicit usage triggers (design, build, review, debug; React Native, Flutter, native, iOS, Android; heuristic audit script) and a Portuguese (Brazil) sentence for pt-BR discovery. |
| `name` / `license` | Kept `mobile-design`; added `license: Complete terms in LICENSE.txt` pointing at the preserved MIT text. |
| `allowed-tools` | Removed the Claude Code field (`Read, Glob, Grep, Bash`). DSH does not read it and has no equivalent allow-list; tools come from the session. |
| `Working in DSH` | New section explaining the base directory returned by the `skill` tool, absolute-path script invocation, native tools, heuristic scope and language. |
| Runtime script usage | Documented `python "<skill-base>/scripts/mobile_audit.py" "<project>"`, `python3` on macOS/Linux, `--json`, exit codes, and that findings are heuristics, not validation proof. |
| Reference reading | Core-first and topic-driven: read `mobile-design-thinking.md`, `touch-psychology.md` and the target platform file(s); read performance before rendering/list/animation work and the remaining files when the task touches their topic — instead of always loading all ten documents. |
| Clarifying questions | Inspect the project and the user's existing answers first; ask only for gaps, in one batch, using `ask_user_question` when available or directly otherwise; state assumptions and proceed when the user already authorized the work or no interactive answer is possible. |
| Audit script correctness | See the list below. |
| Modification notice | Prominent DSH-adaptation notice at the top of `SKILL.md`; untouched originals remain in `upstream/`. |
| Packaging | Added `dsh/install.py`, `dsh/verify.py` (96 offline checks), bilingual READMEs, `LICENSE` and `NOTICE`. |

### Fixes in `scripts/mobile_audit.py`

The upstream script is kept untouched in `upstream/scripts/mobile_audit.py`. The installed copy is a documented fork that fixes concrete measurement bugs:

1. **Touch targets**: sizes are checked only on interactive components (`Pressable`, `TouchableOpacity`, `TouchableHighlight`, `TouchableWithoutFeedback`, `TouchableNativeFeedback`) through their inline style or referenced `StyleSheet` rules. Decorative 24px icons, images and spacers are no longer critical "touch target" failures.
2. **`lineHeight`**: React Native `lineHeight` is an absolute dp/px number, not a multiplier. It is now paired with the `fontSize` in the same style object and compared as a ratio (e.g. `24 / 16 = 1.5` passes; `30 / 14 = 2.14` is flagged), removing false "too high for mobile" warnings on normal pixel values.
3. **Tab bar count**: counts JSX `<*.Screen>` elements instead of occurrences of `createBottomTabNavigator`/`BottomTab`, so four tabs are no longer reported as six items.
4. **`ScrollView` + `.map()`**: detection now works across lines, so the critical pattern is actually caught when the items map is on another line.
5. **`allowFontScaling`**: React Native text scales by default; only an explicit `allowFontScaling: false` (object property or JSX prop) is reported instead of warning on every fixed `fontSize`.
6. **Tab state**: removed the incorrect `lazy: false` warning; it now flags `unmountOnBlur: true`, which really discards tab state.
7. **Flutter/Dart**: skipped with an explicit counter and report note instead of being scored with React Native regex rules (such as recommending Jest for a Dart app).
8. **CLI**: `--help` (exit 0), a clear usage message, and exit code 2 with an error for a non-existent path instead of a misleading "0 files checked, PASS".

To keep the report shape compatible, `get_report()` keeps all upstream keys and adds `flutter_files_skipped`.

## Verification

Run the offline checks:

```powershell
python dsh\verify.py
```

```bash
python3 dsh/verify.py
```

The verifier makes no network requests and no model calls. Its **96 checks** cover:

- SHA-256 integrity of the pinned upstream snapshot (14 component files plus the repository LICENSE);
- payload contents, byte-identical reference documents and MIT license, untouched upstream copies;
- `SKILL.md` frontmatter, discovery triggers, DSH adaptation notice, preserved guidance headings, and that every relative markdown link resolves and all 12 reference files are linked;
- audit-script syntax and behaviour on synthetic React Native and Flutter fixtures: detection of the critical upstream patterns, all fixes listed above, CLI exit codes, `--json` and text output;
- installer behaviour in temporary directories (`--dest`, `--project`, `--dry-run`, `DSH_SKILLS_DIR`, `DSH_HOME`, idempotent reinstall, preservation of unrelated skills, argument validation);
- that the installed bundle in the selected skills directory matches the payload byte-for-byte and that its script runs correctly.

If you installed into a project scope, pass `--project` to `verify.py` too, or pass the same `--dest`.

Tested in this environment with **DSH `0.3.0-rc.2`** (Desktop Next `2.0.28-next`), Python 3.14.7 on Windows, with live catalog refresh and real skill loading (the `skill` tool returned the skill body and its base directory). The payload is portable to DSH on macOS and Linux, where `python3` is usually the command name.

> The live DSH catalog/load check is a separate runtime verification; `verify.py` stays offline and deterministic.

## Repository structure

```text
.
├── README.md                         # English (primary)
├── README.pt-BR.md                   # Português (Brasil)
├── LICENSE                           # MIT license of the adaptation
├── NOTICE                            # Attribution and summary of modifications
├── dsh/
│   ├── install.py                    # Installs the skill into a DSH skills root
│   ├── verify.py                     # Offline verification (96 checks)
│   └── skills/
│       └── mobile-design/
│           ├── SKILL.md              # Adapted skill payload
│           ├── LICENSE.txt           # Original MIT license, unchanged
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
│               └── mobile_audit.py   # Adapted heuristic audit
└── upstream/
    ├── SKILL.md                      # Untouched original skill (reference)
    ├── decision-trees.md             # ... the 12 original reference documents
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
    │   └── mobile_audit.py           # Untouched original script
    └── LICENSE.txt                   # MIT license of the source repository at the pinned commit
```

## Origin and attribution

| Item | Value |
| --- | --- |
| Component page | [aitmpl.com — creative-design/mobile-design](https://www.aitmpl.com/component/skills/creative-design/mobile-design) |
| Source repository | [`davila7/claude-code-templates`](https://github.com/davila7/claude-code-templates) |
| Component path | `cli-tool/components/skills/creative-design/mobile-design` |
| Pinned commit | `1deb97c72161528f6b7d84bc5117ae4be2e42735` (2026-01-25) |
| SHA-256 of upstream `SKILL.md` | `ec74cda5e1954572e4282c3aaa9c1c32ec743cef83c53f8aef622c00dc8f0682` |
| SHA-256 of upstream `scripts/mobile_audit.py` | `7d9f7b6813c8decb159462259ce09a6bc91ecfc602971c20ca3919981ac9efe6` |
| SHA-256 of upstream repository `LICENSE` | `15cc073ffa3a01bb7da145aeae2a842b473860d142c92485536ee9c91195a705` |
| License | MIT — the component directory has no separate license file, so the repository-root MIT license applies. It is kept unchanged as `upstream/LICENSE.txt` and shipped in the payload as `LICENSE.txt`. |

`upstream/` mirrors the 14 files of the component directory exactly as at the pinned commit, plus the repository-root `LICENSE` saved as `LICENSE.txt`. The original `SKILL.md` and `scripts/mobile_audit.py` were modified only in the DSH payload; all other payload documents are byte-identical to upstream.

## License

This repository is distributed under the **MIT License** — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).

The original `mobile-design` skill is © 2025 Daniel (San) Ávila and distributed under the MIT License. Its license text is preserved unchanged. This DSH adaptation is © 2026 Miguel (GitHub: [Miguel156](https://github.com/Miguel156)), is independent, and is not endorsed by the original authors.

When redistributing, keep the copyright and permission notice, the attribution in [`NOTICE`](NOTICE), and a prominent notice that the files were modified.

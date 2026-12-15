#!/usr/bin/env python3
"""Offline verification for the DSH-adapted mobile-design skill.

Checks the pinned upstream source, the DSH payload, frontmatter and links, the
heuristic audit script's behaviour on synthetic fixtures, the installer's
behaviour in temporary directories, and the installed skill. It makes no
network requests, runs no model calls, and never modifies the installed skill.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
UPSTREAM = ROOT / "upstream"
PAYLOAD = HERE / "skills" / "mobile-design"
INSTALLER = HERE / "install.py"
SKILL_NAME = "mobile-design"
UPSTREAM_COMMIT = "1deb97c72161528f6b7d84bc5117ae4be2e42735"

UPSTREAM_HASHES = {
    "SKILL.md": "ec74cda5e1954572e4282c3aaa9c1c32ec743cef83c53f8aef622c00dc8f0682",
    "decision-trees.md": "ed7e218bdd40a6d6614974acf4d54772bc6384536d747ac7e4f378870388b0d3",
    "mobile-backend.md": "b46b4c0d122de115ed85a8ea814c898cebecb6338f58008b8ce23f28d136dcb2",
    "mobile-color-system.md": "9e6e302b1a03179811cbe15b8cba70eca5c6dbd42396d9efbc331d704c9b86b1",
    "mobile-debugging.md": "647fed510688212d3025c3f1ab06aae44dc5c19d245521de400d2575699e8008",
    "mobile-design-thinking.md": "0f0f8aa1e4b081c61de164572c46ccee716904ca1a4483e3bd0d2ed7996b074a",
    "mobile-navigation.md": "1d9aefcd45146bc39aa4ac12b27e89343cc1f206ea2dafa41269e72433930711",
    "mobile-performance.md": "1acdf49acba81035b6e11870b5e2b80e2b585178f6b524065c6937fb42da7059",
    "mobile-testing.md": "a940bd0c2d5204f83b1b8e2214e938e2a4b0e68e72e7b63b175c33d7bb8bdd12",
    "mobile-typography.md": "40253bb17ed0bdacef06c0f0f27233ba03274aa1587f0c96215025aaefc0316a",
    "platform-android.md": "672a828fa4cd2d85dfe6aba379c1f65bffd4d9abf484da58e2d39b6abf0b16ef",
    "platform-ios.md": "3843ee18984f68ab5fa022976f2015429788baff5f8af0dd56d6298792e09396",
    "touch-psychology.md": "ec131aea1ce39b8d46d1c491ee4839510979d2f60ee7698e2ad1aed2c48b6146",
    "scripts/mobile_audit.py": "7d9f7b6813c8decb159462259ce09a6bc91ecfc602971c20ca3919981ac9efe6",
    "LICENSE.txt": "15cc073ffa3a01bb7da145aeae2a842b473860d142c92485536ee9c91195a705",
}
REFERENCE_FILES = sorted(name for name in UPSTREAM_HASHES if name.endswith(".md") and name != "SKILL.md")
PAYLOAD_FILES = sorted(set(UPSTREAM_HASHES))

BAD_RN = """\
import React from 'react';
import { View, Text, ScrollView, FlatList, TouchableOpacity, Animated } from 'react-native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import AsyncStorage from '@react-native-async-storage/async-storage';

const Tab = createBottomTabNavigator();

export default function BadScreen({ items, token }) {
  AsyncStorage.setItem('token', token);
  const anim = new Animated.Value(0);
  Animated.timing(anim, { toValue: 1, duration: 200, useNativeDriver: true }).start();
  return (
    <ScrollView>
      <TouchableOpacity onPress={() => save()}><Text>Save</Text></TouchableOpacity>
      {items.map((item) => <View key={item.id}><Text>{item.title}</Text></View>)}
      <FlatList data={items} renderItem={({ item }) => <Text>{item.title}</Text>} />
      <Tab.Screen name="Home" component={Home} />
      <Tab.Screen name="Search" component={Search} />
      <Tab.Screen name="Profile" component={Profile} />
      <Tab.Screen name="Settings" component={Settings} />
    </ScrollView>
  );
}
"""

GOOD_RN = """\
import React, { useCallback, useEffect } from 'react';
import { Text, FlatList, Pressable, Animated, SafeAreaView, StyleSheet, useColorScheme } from 'react-native';

const ITEM_HEIGHT = 72;
const ListItem = React.memo(function ListItem({ item, onPress }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={item.title} android_ripple={{ color: '#333' }} onPress={() => onPress(item.id)} style={({ pressed }) => [styles.item, pressed && { opacity: 0.7 }]}>
      <Text style={styles.title}>{item.title}</Text>
    </Pressable>
  );
});

export default function GoodScreen({ items, onSelect }) {
  const scheme = useColorScheme();
  const opacity = React.useRef(new Animated.Value(0)).current;
  useEffect(() => {
    Animated.timing(opacity, { toValue: 1, duration: 200, useNativeDriver: true }).start();
    const sub = subscribe();
    return () => sub.remove();
  }, [opacity]);
  const renderItem = useCallback(({ item }) => <ListItem item={item} onPress={onSelect} />, [onSelect]);
  const keyExtractor = useCallback((item) => item.id, []);
  const getItemLayout = useCallback((data, index) => ({ length: ITEM_HEIGHT, offset: ITEM_HEIGHT * index, index }), []);
  return (
    <SafeAreaView style={[styles.container, scheme === 'dark' && styles.dark]}>
      <FlatList data={items} renderItem={renderItem} keyExtractor={keyExtractor} getItemLayout={getItemLayout} removeClippedSubviews maxToRenderPerBatch={10} windowSize={5} />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F7F7F2' },
  dark: { backgroundColor: '#121212' },
  item: { minHeight: 48, paddingHorizontal: 16, justifyContent: 'center' },
  title: { fontSize: 16, lineHeight: 22, color: '#1C1C1E' },
  icon: { width: 24, height: 24 },
});
"""

FLUTTER = """\
import 'package:flutter/material.dart';

class HomePage extends StatelessWidget {
  const HomePage({super.key});
  @override
  Widget build(BuildContext context) {
    return Scaffold(appBar: AppBar(title: const Text('Home')), body: const Center(child: Text('Hello')));
  }
}
"""

TOUCH_INLINE_SMALL = """\
import { Pressable, View } from 'react-native';
export function Close() {
  return <Pressable onPress={go} style={{ width: 32, height: 32 }} accessibilityLabel="Close"><View /></Pressable>;
}
"""

TOUCH_RULE_SMALL = """\
import React from 'react';
import { TouchableOpacity, Text, StyleSheet } from 'react-native';
export function Btn({ onPress }) {
  return <TouchableOpacity style={styles.cta} onPress={onPress}><Text>Go</Text></TouchableOpacity>;
}
const styles = StyleSheet.create({
  cta: { height: 40, paddingHorizontal: 16 },
  icon: { width: 20, height: 20 },
});
"""

TOUCH_RULE_OK = """\
import React from 'react';
import { TouchableOpacity, Text, StyleSheet } from 'react-native';
export function Btn({ onPress }) {
  return <TouchableOpacity style={styles.button} onPress={onPress}><Text>Go</Text></TouchableOpacity>;
}
const styles = StyleSheet.create({
  button: { minHeight: 48, width: 48 },
});
"""

TABS_TEMPLATE = """\
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { View } from 'react-native';
const Tab = createBottomTabNavigator();
export default function Nav() {
  return (<Tab.Navigator>
{screens}
  </Tab.Navigator>);
}
"""


def tabs(count: int) -> str:
    rows = "\n".join(
        f'    <Tab.Screen name="Tab{i}" component={{Screen{i}}} />' for i in range(count)
    )
    return TABS_TEMPLATE.replace("{screens}", rows)


ALLOW_FONT_SCALING_FALSE = """\
import { Text } from 'react-native';
export const A = () => <Text allowFontScaling={false}>Hi</Text>;
"""

UNMOUNT_ON_BLUR = """\
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { View } from 'react-native';
const Tab = createBottomTabNavigator();
export const Nav = () => (<Tab.Screen name="Home" component={Home} options={{ unmountOnBlur: true }} />);
"""

LOOSE_LINE_HEIGHT = """\
import { Text, StyleSheet } from 'react-native';
export const T = () => <Text style={styles.t}>Hello</Text>;
const styles = StyleSheet.create({ t: { fontSize: 14, lineHeight: 30 } });
"""


def default_destination() -> Path:
    if os.environ.get("DSH_SKILLS_DIR"):
        return Path(os.environ["DSH_SKILLS_DIR"]).expanduser()
    dsh_home = os.environ.get("DSH_HOME")
    base = Path(dsh_home).expanduser() if dsh_home else Path.home() / ".dsh"
    return base / "skills"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run(cmd, cwd=None, env=None):
    return subprocess.run(
        [str(part) for part in cmd],
        cwd=str(cwd) if cwd else None,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=90,
    )


def output(proc) -> str:
    return proc.stdout.decode("utf-8", errors="replace").strip()


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        return None, text
    parts = text.split("---\n", 2)
    if len(parts) != 3 or parts[0] != "":
        return None, text
    fields: dict[str, str] = {}
    for line in parts[1].splitlines():
        if not line or line[0] in " \t" or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        fields[key.strip()] = value.strip()
    return fields, parts[2]


def tree_files(root: Path) -> set[str]:
    if not root.is_dir():
        return set()
    return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


def audit_json(script: Path, source, filename="Sample.tsx"):
    with tempfile.TemporaryDirectory(prefix="dsh-mobile-verify-") as tmp:
        project = Path(tmp) / "project"
        project.mkdir()
        (project / filename).write_text(source, encoding="utf-8")
        proc = run([sys.executable, script, project, "--json"])
        try:
            data = json.loads(output(proc))
        except Exception:
            data = None
        return proc.returncode, data, output(proc)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", help="installed skills directory to verify")
    parser.add_argument(
        "--project", action="store_true", help="verify <current-directory>/.dsh/skills"
    )
    args = parser.parse_args()
    if args.dest and args.project:
        parser.error("use either --dest or --project, not both")
    if args.dest:
        dest = Path(args.dest).expanduser().resolve()
    elif args.project:
        dest = (Path.cwd() / ".dsh" / "skills").resolve()
    else:
        dest = default_destination().resolve()

    failures: list[str] = []
    passed = 0

    def check(label: str, condition: bool, detail: str = "") -> None:
        nonlocal passed
        if condition:
            passed += 1
            print(f"PASS  {label}")
        else:
            failures.append(label if not detail else f"{label}: {detail}")
            print(f"FAIL  {label}" + (f" - {detail}" if detail else ""))

    print(f"Verifying DSH mobile-design skill installation in: {dest}")

    # --- 1. Pinned upstream snapshot -------------------------------------
    expected_upstream = set(UPSTREAM_HASHES)
    check(
        "upstream snapshot has the 14 component files plus the repository LICENSE",
        tree_files(UPSTREAM) == expected_upstream,
        f"got {sorted(tree_files(UPSTREAM))}",
    )
    for name, expected in sorted(UPSTREAM_HASHES.items()):
        path = UPSTREAM / name
        actual = sha256(path.read_bytes()) if path.is_file() else "missing"
        check(f"upstream {name} matches pinned sha256", actual == expected, f"got {actual}")

    # --- 2. DSH payload --------------------------------------------------
    check(
        "payload contains exactly the expected skill files",
        tree_files(PAYLOAD) == set(PAYLOAD_FILES),
        f"got {sorted(tree_files(PAYLOAD))}",
    )
    for name in REFERENCE_FILES:
        a, b = PAYLOAD / name, UPSTREAM / name
        check(
            f"reference {name} is byte-identical to upstream",
            a.is_file() and b.is_file() and a.read_bytes() == b.read_bytes(),
        )
    license_bytes = (PAYLOAD / "LICENSE.txt").read_bytes()
    check(
        "payload LICENSE.txt is the untouched upstream MIT license",
        license_bytes == (UPSTREAM / "LICENSE.txt").read_bytes()
        and b"MIT License" in license_bytes
        and sha256(license_bytes) == UPSTREAM_HASHES["LICENSE.txt"],
    )
    skill_text = (PAYLOAD / "SKILL.md").read_text(encoding="utf-8")
    fields, body = parse_frontmatter(skill_text)
    check("SKILL.md has parseable YAML frontmatter", fields is not None and bool(body.strip()))
    fields = fields or {}
    check("frontmatter name is mobile-design (kebab-case)", fields.get("name") == "mobile-design")
    description = fields.get("description", "")
    check("frontmatter description is non-empty and not too long", 40 <= len(description) <= 1024, f"len={len(description)}")
    for trigger in ("React Native", "Flutter", "native", "iOS", "Android", "Também"):
        check(f"description includes discovery trigger '{trigger}'", trigger in description)
    check(
        "Claude Code field 'allowed-tools' is absent (DSH uses session tools)",
        "allowed-tools" not in fields and "allowed-tools" not in skill_text.split("---\n", 2)[1],
    )
    check(
        "frontmatter license points to LICENSE.txt",
        fields.get("license") == "Complete terms in LICENSE.txt",
    )
    check("DSH adaptation notice is prominent in SKILL.md", "DSH adaptation: modified from the upstream" in skill_text)
    check("'Working in DSH' section exists", "## Working in DSH" in skill_text)
    check("SKILL.md explains resolving files against the DSH skill base directory", "base directory" in skill_text and "skill` tool" in skill_text)
    check("SKILL.md names ask_user_question for clarifying questions", "ask_user_question" in skill_text)
    check("SKILL.md documents running the script by its skill-base absolute path", '"<skill-base>/scripts/mobile_audit.py"' in skill_text)
    check("SKILL.md calls the audit heuristic and does not claim proof", "heuristic" in skill_text.lower() and "never prove" in skill_text)
    check("SKILL.md states Flutter/Dart files are skipped", "skips Flutter/Dart files" in skill_text)
    for heading in (
        "# Mobile Design System",
        "## 🔴 MANDATORY: Read Reference Files Before Working!",
        "### ⛔ AI MOBILE ANTI-PATTERNS (FORBIDDEN LIST)",
        "## 📝 CHECKPOINT (MANDATORY Before Any Mobile Work)",
        "## 🔧 Framework Decision Tree",
        "## 📋 Pre-Development Checklist",
    ):
        check(f"upstream guidance preserved: {heading[:48]}", heading in skill_text)
    links = set(re.findall(r"\]\(([^)#]+\.md)\)", skill_text))
    check("all relative markdown links in SKILL.md resolve inside the payload", all((PAYLOAD / link).is_file() for link in links), f"links={sorted(links)}")
    check("SKILL.md links all 12 reference files", links == set(REFERENCE_FILES), f"missing={sorted(set(REFERENCE_FILES) - links)}")
    script_text = (PAYLOAD / "scripts" / "mobile_audit.py").read_text(encoding="utf-8")
    check("audit script carries DSH adaptation notes", "DSH-adapted fork" in script_text)
    try:
        compile(script_text, str(PAYLOAD / "scripts" / "mobile_audit.py"), "exec")
        compiles = True
    except SyntaxError as exc:
        compiles = False
        detail = str(exc)
    else:
        detail = ""
    check("payload audit script compiles", compiles, detail)

    # --- 3. Audit script behaviour --------------------------------------
    payload_script = PAYLOAD / "scripts" / "mobile_audit.py"
    code, data, raw = audit_json(payload_script, BAD_RN, "BadScreen.tsx")
    check("bad RN fixture: --json valid, exit 1, compliant false", code == 1 and isinstance(data, dict) and data.get("compliant") is False, raw[:300])
    data = data or {}
    issues = data.get("issues", [])
    warnings = data.get("warnings", [])
    check("bad RN fixture: ScrollView + multiline .map detected", any("ScrollView with .map()" in i for i in issues))
    check("bad RN fixture: FlatList without keyExtractor detected", any("FlatList without keyExtractor" in i for i in issues))
    check("bad RN fixture: token in AsyncStorage detected", any("AsyncStorage" in i for i in issues))
    check("bad RN fixture: no bogus lineHeight-px warning", not any("too high for mobile" in w for w in warnings))
    check("bad RN fixture: 4 Tab.Screen items are not miscounted as 6", not any("tab bar items" in w for w in warnings))
    check("bad RN fixture: decorative 24px icon is not a touch target", not any("Touch Target" in i for i in issues))

    code, data, raw = audit_json(payload_script, GOOD_RN, "GoodScreen.tsx")
    data = data or {}
    check("good RN fixture: exit 0, compliant true, no critical issues", code == 0 and data.get("compliant") is True and data.get("issues") == [], raw[:300])
    warnings = data.get("warnings", [])
    check("good RN fixture: no Touch Target false positive for 24px icon", not any("Touch Target" in w for w in warnings))
    check("good RN fixture: no lineHeight false positive", not any("lineHeight" in w for w in warnings))
    check("good RN fixture: no allowFontScaling false positive", not any("allowFontScaling" in w or "Fixed font sizes" in w for w in warnings))

    code, data, raw = audit_json(payload_script, TOUCH_INLINE_SMALL)
    data = data or {}
    check("touch targets: inline 32px Pressable is flagged", code == 1 and any("Touch Target" in i and "width 32px" in i for i in data.get("issues", [])), raw[:300])
    code, data, raw = audit_json(payload_script, TOUCH_RULE_SMALL)
    data = data or {}
    check("touch targets: referenced 40px StyleSheet rule is flagged", code == 1 and any("Touch Target" in i and 'style rule "cta"' in i and "height 40px" in i for i in data.get("issues", [])), raw[:300])
    check("touch targets: unreferenced 20px icon rule is not flagged", not any("icon" in i or "20px" in i for i in data.get("issues", []) + data.get("warnings", [])))
    code, data, raw = audit_json(payload_script, TOUCH_RULE_OK)
    data = data or {}
    check("touch targets: 48px rule is accepted", data.get("issues") == [], raw[:300])

    code, data, raw = audit_json(payload_script, tabs(4))
    data = data or {}
    check("tabs: 4 Tab.Screen items produce no max-items warning", not any("tab bar items" in w for w in data.get("warnings", [])), raw[:300])
    code, data, raw = audit_json(payload_script, tabs(6))
    data = data or {}
    check("tabs: 6 Tab.Screen items trigger the max-items warning", any("6 tab bar items" in w for w in data.get("warnings", [])), raw[:300])
    code, data, raw = audit_json(payload_script, ALLOW_FONT_SCALING_FALSE)
    data = data or {}
    check("typography: explicit allowFontScaling: false is flagged", any("allowFontScaling: false" in w for w in data.get("warnings", [])), raw[:300])
    code, data, raw = audit_json(payload_script, UNMOUNT_ON_BLUR)
    data = data or {}
    check("navigation: unmountOnBlur: true is flagged", any("unmountOnBlur" in w for w in data.get("warnings", [])), raw[:300])
    code, data, raw = audit_json(payload_script, LOOSE_LINE_HEIGHT)
    data = data or {}
    check("typography: loose lineHeight ratio is flagged", any("lineHeight 30 is 2.14x fontSize 14" in w for w in data.get("warnings", [])), raw[:300])

    code, data, raw = audit_json(payload_script, FLUTTER, "home_page.dart")
    data = data or {}
    check("flutter fixture: skipped with no bogus RN warnings and exit 0", code == 0 and data.get("files_checked") == 0 and data.get("flutter_files_skipped") == 1 and data.get("warnings") == [], raw[:300])

    with tempfile.TemporaryDirectory(prefix="dsh-mobile-cli-") as tmp:
        fixture = Path(tmp) / "BadScreen.tsx"
        fixture.write_text(BAD_RN, encoding="utf-8")
        no_args = run([sys.executable, payload_script])
        check("CLI: no arguments prints usage and exits 1", no_args.returncode == 1 and "Usage:" in output(no_args))
        help_proc = run([sys.executable, payload_script, "--help"])
        check("CLI: --help prints usage and exits 0", help_proc.returncode == 0 and "Usage:" in output(help_proc))
        missing = run([sys.executable, payload_script, str(Path(tmp) / "nope")])
        check("CLI: missing path exits 2 with an error", missing.returncode == 2 and "path not found" in output(missing))
        text_proc = run([sys.executable, payload_script, str(fixture)])
        text = output(text_proc)
        check("CLI: text report works on a single file", text_proc.returncode == 1 and "ISSUES (" in text and "1 React Native file(s) checked" in text, text[:300])

    # --- 4. Installer behaviour ------------------------------------------
    with tempfile.TemporaryDirectory(prefix="dsh-mobile-install-") as tmp_name:
        tmp = Path(tmp_name)
        base_env = os.environ.copy()
        base_env.pop("DSH_SKILLS_DIR", None)
        base_env.pop("DSH_HOME", None)

        dry_dest = tmp / "dry-skills"
        proc = run([sys.executable, INSTALLER, "--dest", dry_dest, "--dry-run"], env=base_env)
        check("installer: --dry-run exits 0 and writes nothing", proc.returncode == 0 and "Dry run only" in output(proc) and not dry_dest.exists())

        dest_a = tmp / "skills-a"
        (dest_a / "other-skill").mkdir(parents=True)
        (dest_a / "other-skill" / "SKILL.md").write_text("keep me\n", encoding="utf-8")
        proc = run([sys.executable, INSTALLER, "--dest", dest_a], env=base_env)
        installed_a = dest_a / SKILL_NAME
        check("installer: --dest exits 0 and creates the skill bundle", proc.returncode == 0 and (installed_a / "SKILL.md").is_file(), output(proc)[-300:])
        check(
            "installer: installed files equal the payload",
            tree_files(installed_a) == set(PAYLOAD_FILES)
            and all(
                (installed_a / name).read_bytes() == (PAYLOAD / name).read_bytes()
                for name in PAYLOAD_FILES
            ),
        )
        proc = run([sys.executable, INSTALLER, "--dest", dest_a], env=base_env)
        check(
            "installer: reinstall is idempotent and preserves unrelated skills",
            proc.returncode == 0
            and (dest_a / "other-skill" / "SKILL.md").read_text(encoding="utf-8") == "keep me\n"
            and (installed_a / "SKILL.md").is_file(),
        )

        env_dir = base_env.copy()
        env_dir["DSH_SKILLS_DIR"] = str(tmp / "env-skills")
        proc = run([sys.executable, INSTALLER], env=env_dir)
        check("installer: honours DSH_SKILLS_DIR", proc.returncode == 0 and (tmp / "env-skills" / SKILL_NAME / "SKILL.md").is_file(), output(proc)[-300:])

        env_home = base_env.copy()
        env_home["DSH_HOME"] = str(tmp / "dsh-home")
        proc = run([sys.executable, INSTALLER], env=env_home)
        check("installer: falls back to <DSH_HOME>/skills", proc.returncode == 0 and (tmp / "dsh-home" / "skills" / SKILL_NAME / "SKILL.md").is_file(), output(proc)[-300:])

        project_dir = tmp / "project"
        project_dir.mkdir()
        proc = run([sys.executable, INSTALLER, "--project"], cwd=project_dir, env=base_env)
        check("installer: --project installs into <cwd>/.dsh/skills", proc.returncode == 0 and (project_dir / ".dsh" / "skills" / SKILL_NAME / "SKILL.md").is_file(), output(proc)[-300:])

        proc = run([sys.executable, INSTALLER, "--dest", str(tmp / "x"), "--project"], env=base_env)
        check("installer: rejects --dest together with --project", proc.returncode == 2)

        code, data, raw = audit_json(installed_a / "scripts" / "mobile_audit.py", BAD_RN)
        data = data or {}
        check("installed audit script flags the bad RN fixture", code == 1 and any("ScrollView with .map()" in i for i in data.get("issues", [])), raw[:300])

    # --- 5.Installed skill in the selected destination -------------------
    installed_dir = dest / SKILL_NAME
    check(f"installed bundle exists at {installed_dir / 'SKILL.md'}", (installed_dir / "SKILL.md").is_file())
    if installed_dir.is_dir():
        check(
            "installed skill has exactly the payload files",
            tree_files(installed_dir) == set(PAYLOAD_FILES),
            f"got {sorted(tree_files(installed_dir))}",
        )
        mismatched = [
            name for name in PAYLOAD_FILES
            if not (installed_dir / name).is_file()
            or sha256((installed_dir / name).read_bytes()) != sha256((PAYLOAD / name).read_bytes())
        ]
        check("installed files are byte-identical to the payload", not mismatched, f"mismatched={mismatched}")
        code, data, raw = audit_json(installed_dir / "scripts" / "mobile_audit.py", GOOD_RN)
        data = data or {}
        check(
            "installed audit script passes the good RN fixture with exit 0",
            code == 0 and data.get("compliant") is True and data.get("issues") == [],
            raw[:300],
        )
    else:
        print("\nRe-run: python dsh/install.py")

    print()
    if failures:
        print(f"{passed} passed, {len(failures)} FAILED")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(f"All {passed} checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

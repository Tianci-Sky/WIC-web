#!/usr/bin/env python3
"""Phase 0 validator for the Glitch Purple planning package.

Checks:
- required documents exist and are non-empty
- CSV headers, unique IDs, cross references
- backlog dependencies and phases
- checklist size
- JSON configs parse
- OpenAPI file has the expected endpoints
- Markdown relative links resolve

Only uses the Python standard library. Run from anywhere:
    python tools/validate_phase0.py
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []
WARNINGS: list[str] = []


def err(message: str) -> None:
    ERRORS.append(message)


def warn(message: str) -> None:
    WARNINGS.append(message)


def read_text(relative: str) -> str:
    path = ROOT / relative
    if not path.exists():
        err(f"missing file: {relative}")
        return ""
    return path.read_text(encoding="utf-8")


def require_docs() -> None:
    required = [
        "README.md",
        "docs/00-INDEX.md",
        "docs/01-VISION-LOOP.md",
        "docs/02-COMBAT.md",
        "docs/03-ACADEMY-CODEX.md",
        "docs/04-WORLD-ART.md",
        "docs/05-WISH-AI.md",
        "docs/06-PROGRESSION-ECONOMY.md",
        "docs/07-DATA-PERSISTENCE.md",
        "docs/08-ARCHITECTURE.md",
        "docs/09-PROJECT-STRUCTURE.md",
        "docs/10-SECURITY.md",
        "docs/11-UIUX-LOCALIZATION.md",
        "docs/12-AUDIO.md",
        "docs/13-WEBSITE.md",
        "docs/14-LIVEOPS-QA.md",
        "docs/15-ROADMAP.md",
        "docs/16-CHECKLIST.md",
        "docs/17-TEAM-RISKS-DECISIONS.md",
        "docs/18-CONVENTIONS.md",
        "design/lore/world-bible-skeleton.md",
        "backlog/backlog.csv",
        "backlog/milestones.md",
        "website/README.md",
        "website/pages.md",
        "website/content-sync.md",
        "website/security.md",
        "website/api/openapi.yaml",
        "assets/manifest.csv",
        "default.project.json",
        "rokit.toml",
        "wally.toml",
        "selene.toml",
        ".stylua.toml",
        ".luaurc",
        ".github/workflows/ci.yml",
        "tools/validate_phase0.py",
    ]
    for relative in required:
        path = ROOT / relative
        if not path.exists():
            err(f"missing required file: {relative}")
        elif path.stat().st_size == 0:
            err(f"empty required file: {relative}")


CSV_SPECS: dict[str, dict] = {
    "design/balance/attack_styles.csv": {
        "columns": [
            "id",
            "name_zh",
            "name_en",
            "trainer_npc",
            "combo_count",
            "duration_s",
            "range_studs",
            "damage_sequence",
            "knockback",
            "air_attack",
            "charge_attack",
            "mastery_ranks",
            "release_phase",
        ],
        "expected_rows": 6,
    },
    "design/balance/weapons.csv": {
        "columns": [
            "id",
            "name_zh",
            "name_en",
            "rarity",
            "style_tags",
            "power",
            "speed",
            "defense",
            "passive",
            "source",
            "release_phase",
        ],
        "expected_rows": 8,
    },
    "design/balance/abilities.csv": {
        "columns": ["id", "element", "name_zh", "name_en", "tier", "description", "passive", "release_phase"],
        "expected_rows": 3,
    },
    "design/balance/skills.csv": {
        "columns": [
            "id",
            "ability_id",
            "slot",
            "name_zh",
            "name_en",
            "kind",
            "base_damage",
            "scaling",
            "cooldown_s",
            "energy_cost",
            "cast_time_s",
            "range_studs",
            "radius_studs",
            "hits",
            "status_effect",
            "anim_id",
            "vfx_id",
            "sfx_id",
        ],
        "expected_rows": 12,
    },
    "design/balance/courses.csv": {
        "columns": [
            "id",
            "name_zh",
            "name_en",
            "teacher_npc",
            "location",
            "duration_min",
            "objectives",
            "rewards_credits",
            "rewards_mastery",
            "codex_unlock",
            "release_phase",
        ],
        "expected_rows": 6,
    },
    "design/balance/economy.csv": {
        "columns": ["id", "currency", "source", "amount", "cap", "notes"],
        "expected_rows": 18,
    },
    "design/balance/progression.csv": {
        "columns": ["level", "xp_to_next", "cumulative_xp", "unlock", "notes"],
        "expected_rows": 10,
        "id_column": "level",
    },
    "design/balance/npcs.csv": {
        "columns": ["id", "name_zh", "role", "location", "schedule", "dialogue_id", "services"],
        "expected_rows": 24,
    },
    "design/balance/enemies_bosses.csv": {
        "columns": ["id", "name_zh", "type", "level", "hp", "damage", "phases", "loot", "notes"],
        "expected_rows": 4,
    },
    "design/balance/codex.csv": {
        "columns": ["id", "category", "title_zh", "unlock_source", "public", "canon", "notes"],
        "expected_rows": 20,
    },
    "backlog/backlog.csv": {
        "columns": ["id", "epic", "task", "owner", "phase", "estimate_days", "depends_on", "acceptance"],
        "expected_rows": 100,
    },
}

TABLES: dict[str, list[dict]] = {}


def load_csv(relative: str) -> list[dict]:
    spec = CSV_SPECS[relative]
    path = ROOT / relative
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fieldnames = reader.fieldnames or []
    missing = [column for column in spec["columns"] if column not in fieldnames]
    if missing:
        err(f"{relative}: missing columns {missing}")
    extras = [column for column in fieldnames if column not in spec["columns"]]
    if extras:
        warn(f"{relative}: extra columns {extras}")
    if len(rows) < spec["expected_rows"]:
        err(f"{relative}: expected at least {spec['expected_rows']} rows, found {len(rows)}")
    id_column = spec.get("id_column", "id")
    seen: set[str] = set()
    for index, row in enumerate(rows, start=2):
        row_id = (row.get(id_column) or "").strip()
        if not row_id:
            err(f"{relative}:{index}: empty {id_column}")
            continue
        if row_id in seen:
            err(f"{relative}:{index}: duplicate {id_column} {row_id}")
        seen.add(row_id)
    return rows


def ids_of(relative: str, column: str = "id") -> set[str]:
    return {row[column].strip() for row in TABLES.get(relative, []) if row.get(column)}


def split_list(value: str) -> list[str]:
    return [part.strip() for part in (value or "").split("|") if part.strip()]


def check_attack_styles() -> None:
    for row in TABLES["design/balance/attack_styles.csv"]:
        sequence = split_list(row["damage_sequence"])
        if len(sequence) != int(row["combo_count"]):
            # Bow uses a "30-70" range and is a single charged shot.
            if not (row["id"] == "style.bow" and row["combo_count"] == "1"):
                err(f"attack_styles: {row['id']} combo_count != damage_sequence length")
        if row["air_attack"] not in {"yes", "no"}:
            err(f"attack_styles: {row['id']} invalid air_attack")
        if row["charge_attack"] not in {"yes", "no"}:
            err(f"attack_styles: {row['id']} invalid charge_attack")
        if row["release_phase"] not in {"launch", "phase8"}:
            err(f"attack_styles: {row['id']} invalid release_phase")


def check_weapons() -> None:
    style_ids = ids_of("design/balance/attack_styles.csv")
    for row in TABLES["design/balance/weapons.csv"]:
        for style_id in split_list(row["style_tags"]):
            if style_id not in style_ids:
                err(f"weapons: {row['id']} references unknown style {style_id}")
        if row["rarity"] not in {"Common", "Rare", "Epic", "Legendary"}:
            err(f"weapons: {row['id']} invalid rarity")


def check_abilities_and_skills() -> None:
    ability_ids = ids_of("design/balance/abilities.csv")
    allowed_status = {"wet", "burn", "shock", "shield", "freeze", "haste", "weaken", "none"}
    by_ability: dict[str, list[str]] = {}
    for row in TABLES["design/balance/skills.csv"]:
        ability_id = row["ability_id"]
        if ability_id not in ability_ids:
            err(f"skills: {row['id']} references unknown ability {ability_id}")
        if row["slot"] not in {"1", "2", "3", "4"}:
            err(f"skills: {row['id']} invalid slot {row['slot']}")
        if float(row["cooldown_s"]) <= 0:
            err(f"skills: {row['id']} cooldown must be > 0")
        if float(row["energy_cost"]) < 0:
            err(f"skills: {row['id']} energy must be >= 0")
        if row["status_effect"] not in allowed_status:
            err(f"skills: {row['id']} invalid status_effect {row['status_effect']}")
        by_ability.setdefault(ability_id, []).append(row["slot"])
    for ability_id, slots in by_ability.items():
        if sorted(slots) != ["1", "2", "3", "4"]:
            err(f"skills: {ability_id} must have exactly slots 1-4, found {slots}")
    for ability_id in ability_ids:
        if ability_id not in by_ability:
            err(f"skills: {ability_id} has no skills")


def check_courses_and_npcs() -> None:
    npc_ids = ids_of("design/balance/npcs.csv")
    codex_ids = ids_of("design/balance/codex.csv")
    for row in TABLES["design/balance/attack_styles.csv"]:
        if row["trainer_npc"] not in npc_ids:
            err(f"attack_styles: {row['id']} references unknown trainer {row['trainer_npc']}")
    for row in TABLES["design/balance/courses.csv"]:
        if row["teacher_npc"] not in npc_ids:
            err(f"courses: {row['id']} references unknown teacher {row['teacher_npc']}")
        for codex_id in split_list(row["codex_unlock"]):
            if codex_id != "none" and codex_id not in codex_ids:
                err(f"courses: {row['id']} references unknown codex {codex_id}")
        if float(row["duration_min"]) <= 0:
            err(f"courses: {row['id']} duration must be > 0")


def check_codex() -> None:
    for row in TABLES["design/balance/codex.csv"]:
        if row["public"] not in {"yes", "no"}:
            err(f"codex: {row['id']} invalid public value")
        if row["canon"] not in {"draft", "canon"}:
            err(f"codex: {row['id']} invalid canon value")
        if row["category"] not in {"history", "magic", "geography", "creature", "academy"}:
            err(f"codex: {row['id']} invalid category")
        if not re.match(r"^codex\.[a-z_]+\.[a-z_]+$", row["id"]):
            err(f"codex: {row['id']} invalid id format")


def check_enemies() -> None:
    weapon_ids = ids_of("design/balance/weapons.csv")
    for row in TABLES["design/balance/enemies_bosses.csv"]:
        for weapon_id in re.findall(r"weapon\.[a-z_]+", row["loot"]):
            if weapon_id not in weapon_ids:
                err(f"enemies: {row['id']} references unknown weapon {weapon_id}")
        if row["type"] not in {"dummy", "enemy", "boss"}:
            err(f"enemies: {row['id']} invalid type")


def check_backlog() -> None:
    rows = TABLES["backlog/backlog.csv"]
    ids = {row["id"] for row in rows}
    if len(rows) < 120:
        err(f"backlog: expected >= 120 rows, found {len(rows)}")
    for row in rows:
        if not re.match(r"^GP-\d{3}$", row["id"]):
            err(f"backlog: invalid id {row['id']}")
        if row["owner"] not in {"Season", "Sky", "Shared"}:
            err(f"backlog: {row['id']} invalid owner {row['owner']}")
        if not re.match(r"^P[0-9]$|^W[0-9]$", row["phase"]):
            err(f"backlog: {row['id']} invalid phase {row['phase']}")
        try:
            float(row["estimate_days"])
        except ValueError:
            err(f"backlog: {row['id']} invalid estimate {row['estimate_days']}")
        for dependency in split_list(row["depends_on"]):
            if dependency not in {"none", "全部"} and dependency not in ids:
                err(f"backlog: {row['id']} unknown dependency {dependency}")


def check_checklist() -> None:
    text = read_text("docs/16-CHECKLIST.md")
    count = text.count("- [ ]")
    if count < 200:
        err(f"checklist: expected >= 200 items, found {count}")
    elif count < 240:
        warn(f"checklist: {count} items (target 240+)")


def check_json() -> None:
    for relative in ["default.project.json", ".luaurc"]:
        path = ROOT / relative
        if not path.exists():
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            err(f"{relative}: invalid JSON: {exc}")


def check_openapi() -> None:
    path = ROOT / "website/api/openapi.yaml"
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    for needle in [
        "openapi: 3.1.0",
        "/v1/health",
        "/v1/wish/interpret",
        "/v1/public/codex",
        "/v1/support/report",
        "WishRequest",
        "WishResponse",
        "bearerAuth",
    ]:
        if needle not in text:
            err(f"openapi.yaml: missing {needle}")


def check_flows() -> None:
    flows = list((ROOT / "design/flows").glob("*.mmd"))
    if len(flows) < 6:
        err(f"flows: expected >= 6, found {len(flows)}")
    for flow in flows:
        text = flow.read_text(encoding="utf-8")
        if "flowchart" not in text:
            err(f"flows: {flow.name} is not a mermaid flowchart")


def check_markdown_links() -> None:
    link_pattern = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for path in ROOT.rglob("*.md"):
        if any(part in {"node_modules", ".git"} for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for target in link_pattern.findall(text):
            target = target.strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "/")):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                err(f"{path.relative_to(ROOT)}: broken link {target}")


MODULES = [
    "Core Framework",
    "Player System",
    "Character System",
    "Input & Camera",
    "Basic Attack System",
    "Weapon System",
    "Combat System",
    "Ability System",
    "Wish & AI System",
    "Academy System",
    "NPC System",
    "Enemy & Boss System",
    "World & Map System",
    "Exploration System",
    "Audio & Music System",
    "Visual & Animation System",
    "UI & UX System",
    "Multiplayer System",
    "Data & Persistence",
    "Inventory & Economy",
    "Progression System",
    "World Codex System",
    "Social System",
    "Live Operations & Admin",
    "Security, Performance & Localization",
]


def check_traceability() -> None:
    index = read_text("docs/00-INDEX.md")
    for module in MODULES:
        if module not in index:
            err(f"00-INDEX: missing module {module}")
    docs = list((ROOT / "docs").glob("*.md"))
    if len(docs) < 19:
        err(f"docs: expected 19 markdown files, found {len(docs)}")


def main() -> int:
    require_docs()
    for relative in CSV_SPECS:
        TABLES[relative] = load_csv(relative)

    check_attack_styles()
    check_weapons()
    check_abilities_and_skills()
    check_courses_and_npcs()
    check_codex()
    check_enemies()
    check_backlog()
    check_checklist()
    check_json()
    check_openapi()
    check_flows()
    check_markdown_links()
    check_traceability()

    print("Phase 0 validation")
    print(f"  docs:        {len(list((ROOT / 'docs').glob('*.md')))}")
    print(f"  csv tables:  {len(TABLES)}")
    print(f"  backlog:     {len(TABLES.get('backlog/backlog.csv', []))}")
    print(f"  checklist:   {read_text('docs/16-CHECKLIST.md').count('- [ ]')}")
    print(f"  flows:       {len(list((ROOT / 'design/flows').glob('*.mmd')))}")

    if WARNINGS:
        print("\nWarnings:")
        for message in WARNINGS:
            print(f"  ! {message}")

    if ERRORS:
        print(f"\nFAILED with {len(ERRORS)} error(s):")
        for message in ERRORS:
            print(f"  - {message}")
        return 1

    print("\nOK: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

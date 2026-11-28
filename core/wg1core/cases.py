"""Studies and their cases (../README.md, the commands `plan`, `solve` and `find`).

A study is a file beside an experiment that names, for that experiment, the toolkits that run it, each toolkit's
settings at each level the experiment declares, the settings every toolkit's case holds at a level (`shared`), and the
level in force: the level whose settings a toolkit uses for every member, the study's `level` or the toolkit's own. It
is checked by `schemas/study.schema.json` and by `problems`, which says what the schema cannot.

A case is one computation: one toolkit, one member, the toolkit's settings at its level in force, the registry file's
argument for that level, and the shared settings at that level. `planned` lists a study's cases as (toolkit, member,
level), one for each toolkit and member. A case's digest is the canonical hash (`canonical.model_hash`) of its content,
the five keys of `CONTENT`: the toolkit's name in the registry file, the level's argument, the member's and the
request's hashes as the experiment pins them, the settings and the shared settings. Names of the study, the
experiment, the member and the level, and the files' paths, are labels and do not enter it, so a renamed or
reformatted member file keeps its case, and 2 and 2.0 are one number. `case_file` is the file a case's program reads,
`case.json`; `varying` is the table of what differs among cases.
"""

from __future__ import annotations

import glob
import json
import re
from pathlib import Path

import jsonschema

from . import canonical

SCHEMA = json.loads((Path(__file__).resolve().parent / "schemas" / "study.schema.json").read_text(encoding="utf-8"))
CONTENT = ("toolkit", "level_arg", "member", "settings", "shared")  # the keys a case's digest covers
FORMAT = 1  # the format of a case file
ABSENT = "-"  # how the table of what varies shows a key a case does not have


def load(path: Path) -> dict:
    """A study file, in the strict YAML subset."""
    return canonical.load_strict(Path(path).read_text(encoding="utf-8"))


def level_in_force(study: dict, toolkit: str) -> str | None:
    """The level whose settings a toolkit uses for every member: its own `level`, else the study's; None when
    neither names one."""
    return study["toolkits"][toolkit].get("level", study.get("level"))


def problems(study: dict, experiment: dict | None, toolkits: dict, registry_dir: Path) -> list[str]:
    """Everything wrong with a study, the schema's errors first. Then, given the experiment it names: a member the
    experiment lacks; a toolkit the registry file lacks or that is not on contract 1, a program that is not a file, a
    code pattern that matches no file; a toolkit with no level in force, a level in force that is not among the
    toolkit's levels, a level of the toolkit that the experiment does not declare or for which the registry file gives
    the toolkit no argument; and shared settings with no entry for a level in force. `toolkits` is the registry file's
    toolkits and `registry_dir` its folder, against which a program and code are read. Without the experiment, only
    the schema's errors are returned."""
    out = [f"{'/'.join(map(str, e.path)) or 'the study'}: {e.message}"
           for e in jsonschema.Draft202012Validator(SCHEMA).iter_errors(study)]
    if out or experiment is None:
        return out
    registry_dir = Path(registry_dir)
    ids = [m["id"] for m in experiment["members"]]
    declared = experiment["levels"]
    out += [f"members: the experiment has no member {m}" for m in study.get("members", []) if m not in ids]
    in_force: dict[str, list[str]] = {}
    for name, entry in study["toolkits"].items():
        tk = toolkits.get(name)
        if tk is None:
            out.append(f"toolkits: {name} is not in the registry file")
        elif tk["contract"] != 1:
            out.append(f"toolkits: {name} is on contract {tk['contract']}; a study runs toolkits on contract 1")
        if "program" in entry and not (registry_dir / entry["program"]).is_file():
            out.append(f"{name}: program: no file {entry['program']}")
        for pattern in entry.get("code", []):
            matched = [f for f in glob.glob(str(registry_dir / pattern))
                       if Path(f).is_file() and not Path(f).name.startswith("test_")]
            if not matched:
                out.append(f"{name}: code: no file matches {pattern}")
        level = level_in_force(study, name)
        if level is None:
            out.append(f"{name}: no level in force; neither the toolkit nor the study names one")
        else:
            in_force.setdefault(level, []).append(name)
            if level not in entry["levels"]:
                out.append(f"{name}: the level in force, {level}, is not among its levels")
        for lv in entry["levels"]:
            if lv not in declared:
                out.append(f"{name}: levels: {lv} is not one of the experiment's levels")
            if tk is not None and tk["contract"] == 1 and lv not in tk["levels"]:
                out.append(f"{name}: levels: the registry file gives {name} no argument for {lv}")
    if "shared" in study:
        out += [f"shared: no settings for {lv}, the level in force of {', '.join(names)}"
                for lv, names in in_force.items() if lv not in study["shared"]]
    return out


def planned(study: dict, experiment: dict, toolkits: list[str] | None = None,
            members: list[str] | None = None) -> list[tuple[str, str, str]]:
    """A study's cases as (toolkit, member, level): for each toolkit in the study's order, each member in the
    study's order, or the experiment's when the study names none, at the toolkit's level in force. `toolkits` and
    `members` keep only the cases they name. Raises ValueError for a name the study does not hold, or when no case
    is left."""
    names = list(study["toolkits"])
    ids = list(study["members"]) if "members" in study else [m["id"] for m in experiment["members"]]
    unknown = [t for t in toolkits or [] if t not in names] + [m for m in members or [] if m not in ids]
    if unknown:
        raise ValueError(f"the study holds no toolkit or member {unknown}")
    out = [(t, m, level_in_force(study, t)) for t in names if toolkits is None or t in toolkits
           for m in ids if members is None or m in members]
    if not out:
        raise ValueError("the study plans no case")
    return out


def content(study: dict, member: dict, toolkit: str, level: str, level_arg) -> dict:
    """What a case states, the keys its digest covers: the toolkit's name in the registry file, the registry file's
    argument for the level, the member's and the request's hashes as the experiment pins them (`member` is the
    experiment's mapping of the member), the toolkit's settings at the level, and the shared settings at the level,
    none when the study states none."""
    return {"toolkit": toolkit, "level_arg": level_arg,
            "member": {"parameter_file_sha256": member["parameter_file_sha256"],
                       "request_file_sha256": member["request_file_sha256"]},
            "settings": study["toolkits"][toolkit]["levels"][level],
            "shared": (study.get("shared") or {}).get(level, {})}


def digest(case: dict) -> str:
    """A case's digest: the canonical hash of the keys of `CONTENT`, read from a case's content or its case file."""
    return canonical.model_hash({k: case[k] for k in CONTENT})


def case_file(case: dict, names: dict, files: dict) -> dict:
    """The case file a case's program reads, `case.json`: its format, its digest, the names it is known by (study,
    experiment, toolkit, member and level), the member's and the request's files relative to the repository's root,
    and the content."""
    return {"format": FORMAT, "case_sha256": digest(case), "names": names, "files": files,
            **{k: case[k] for k in CONTENT}}


def _leaves(value, path: str = "") -> list[tuple[str, object]]:
    """A content's values by dotted path; a list is one value."""
    if isinstance(value, dict):
        out = []
        for key, item in value.items():
            out += _leaves(item, f"{path}.{key}" if path else key)
        return out
    return [(path, value)]


def _shown(value) -> str:
    """A value as the table shows it: a digest cut to 12 hexadecimal digits, a string as it is, anything else as
    compact JSON."""
    if isinstance(value, str):
        return value[:12] if re.fullmatch(r"[0-9a-f]{64}", value) else value
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def varying(cases: list[tuple[str, dict]]) -> list[list[str]]:
    """The table of what varies among cases, header row first. `cases` holds (label, content) pairs. A row is a
    case's label, the first 12 hexadecimal digits of its digest, and its value at each dotted path whose value is not
    the same in every case, numbers compared as the digest compares them; a path a case lacks is shown as `-`."""
    rows = [(label, digest(c), dict(_leaves({k: c[k] for k in CONTENT}))) for label, c in cases]
    paths: list[str] = []
    for _, _, leaves in rows:
        paths += [p for p in leaves if p not in paths]
    differ = [p for p in paths
              if len({canonical.canonical_json(leaves[p]) if p in leaves else None for _, _, leaves in rows}) > 1]
    table = [["case", "digest", *differ]]
    table += [[label, d[:12], *(_shown(leaves[p]) if p in leaves else ABSENT for p in differ)]
              for label, d, leaves in rows]
    return table

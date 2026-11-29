"""The core's tests of studies and their cases, on the tiny model repository of `test_core.make_model` with, added
to it, a second toolkit in the registry file, a second level in the experiment, a study beside the experiment, a
stand-in case program that the study names for both toolkits, and a file the study names in one toolkit's code. A
study plans one case for each toolkit and member at the level in force; a case's digest is of its content and not of
names; a study with a problem is refused; `solve` writes the case file and its program reads it; a second `solve`
skips what is unchanged; a solve refuses to put another case in the place of the one a job's folder holds unless
asked, a job run again starts from an empty folder, and the jobs a solve does not run stay listed; a code pattern that matches a folder enters only its files; `find` reads the manifests and
skips a file that is not JSON; `verify` and `compare` take a study run's jobs from its manifest, and read a copied
run where it now is; and a case job's record carries its digests under the registry schema's tenth draft.

    uv run --project core --with pytest pytest -q core/tests
"""

from __future__ import annotations

import copy
import json
import shutil
import textwrap
from pathlib import Path

import pytest
import yaml

from test_core import git, make_model
from wg1core import canonical, cases, records, runner

CASE_PROGRAM = textwrap.dedent('''
    """A stand-in case program: it takes the case form of the adapter's command, checks the case file as a case
    program must, and writes a results file that the tiny results schema accepts, solving nothing; the kink depends on
    the member's beta, the level's argument, the settings and case_helpers.OFFSET. It writes what it was given to
    received.json."""
    import argparse, json, sys
    from pathlib import Path
    from wg1core import canonical
    sys.dont_write_bytecode = True
    import case_helpers
    NAMES = ("stub", "twin")  # the registry names it serves
    CONTENT = ("toolkit", "level_arg", "member", "settings", "shared")
    ap = argparse.ArgumentParser()
    ap.add_argument("member"); ap.add_argument("--out", required=True); ap.add_argument("--case", required=True)
    ap.add_argument("--request", required=True)
    a = ap.parse_args()
    case = json.loads(Path(a.case).read_text())
    member = canonical.load_strict(Path(a.member).read_text())
    request = canonical.load_strict(Path(a.request).read_text())
    if case["format"] != 1 or case["case_sha256"] != canonical.model_hash({k: case[k] for k in CONTENT}):
        sys.exit("the case file's digest is not its content's")
    if case["toolkit"] not in NAMES:
        sys.exit(f"the case is for {case['toolkit']}, which this program does not serve")
    if (canonical.model_hash(member) != case["member"]["parameter_file_sha256"]
            or canonical.model_hash(request) != case["member"]["request_file_sha256"]):
        sys.exit("a file's hash is not the case's")
    beta, s = member["beta"], case["settings"]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    t = {"kink": 1.25 + 0.01 * case["level_arg"] + beta / 100 + s["shift"] + case_helpers.OFFSET,
         "rule": {"c": [0.5 * beta, 0.75 * beta]}}
    (out / "results.json").write_text(json.dumps({"toolkit": {"name": case["toolkit"], "version": "0.0"}, "types": [t],
        "parameter_file_sha256": canonical.model_hash(member), "request_file_sha256": canonical.model_hash(request)}))
    (out / "methods.yaml").write_text("policy: time-iteration\\n")
    (out / "settings.yaml").write_text(json.dumps({"level_arg": case["level_arg"], **s}) + "\\n")
    (out / "received.json").write_text(json.dumps({"argv": sys.argv[1:], "level_arg": case["level_arg"], "settings": s,
                                                   "shared": case["shared"]}))
''')

CASE_HELPERS = "OFFSET = 0.0\n"

STUDY = {
    "study": "tiny-cases/1", "title": "The tiny experiment's cases", "experiment": "experiment.yaml", "level": "low",
    "toolkits": {
        "stub": {"level": "medium", "program": "case_program.py", "code": ["case_helpers.py"],
                 "levels": {"low": {"shift": 0.0, "points": 3}, "medium": {"shift": 0.0, "points": 6}}},
        "twin": {"program": "case_program.py", "levels": {"low": {"shift": 0.0, "points": 3}}}},
    "shared": {"low": {"nodes": 7}, "medium": {"nodes": 15}}}


def write(path: Path, data: dict) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False))


def make_study(tmp_path: Path) -> dict:
    """The tiny model with a second toolkit, twin, offering low alone; the experiment at low and medium; the study,
    stub at medium by its own level and twin at the study's low; the stand-in case program and the file case_helpers.py,
    which the study names in stub's code; committed."""
    model = make_model(tmp_path)
    harness = model["root"] / "harness"
    (harness / "case_program.py").write_text(CASE_PROGRAM)
    (harness / "case_helpers.py").write_text(CASE_HELPERS)
    registry = yaml.safe_load(model["registry"].read_text())
    registry["toolkits"]["twin"] = {"adapter": "stub_adapter.py", "code": ["stub_adapter.py"], "levels": {"low": 1},
                                    "threads": 1}
    write(model["registry"], registry)
    exp = yaml.safe_load(model["experiment"].read_text())
    exp["levels"] = ["low", "medium"]
    write(model["experiment"], exp)
    model["study"] = model["experiment"].parent / "study.yaml"
    write(model["study"], STUDY)
    git(model["root"], "add", "-A")
    git(model["root"], "commit", "-q", "-m", "a study of the tiny experiment")
    return model


def wg1core(model: dict, *argv: str) -> int:
    return runner.main(["--registry", str(model["registry"]), *argv])


def solve(model: dict, *extra: str) -> int:
    return wg1core(model, "solve", str(model["study"]), "--out", str(model["out"]), *extra)


def manifest(model: dict) -> dict:
    return json.loads((model["out"] / "manifest.json").read_text())


def skipped(model: dict) -> dict:
    return {f"{j['toolkit']}/{j['member']}/{j['level']}": j["skipped"] for j in manifest(model)["jobs"]}


def test_a_study_plans_one_case_per_toolkit_and_member_at_the_level_in_force(tmp_path, capsys):
    model = make_study(tmp_path)
    assert wg1core(model, "plan", str(model["study"])) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].endswith("of the experiment tiny/1: 4 cases")
    assert [line.split()[:3] for line in lines[1:5]] == [["stub", "m1", "medium"], ["stub", "m2", "medium"],
                                                         ["twin", "m1", "low"], ["twin", "m2", "low"]]
    assert "levels in force differ (stub medium, twin low)" in lines[5]
    header = lines[6].split()
    assert header[:3] == ["case", "digest", "toolkit"]
    assert "settings.points" in header and "settings.shift" not in header
    assert not model["out"].exists() and not (model["registry"].parent / "runs").exists()
    study, exp = cases.load(model["study"]), canonical.load_strict(model["experiment"].read_text())
    assert cases.planned(study, exp, members=["m2"]) == [("stub", "m2", "medium"), ("twin", "m2", "low")]
    arguments = {name: tk["levels"] for name, tk in yaml.safe_load(model["registry"].read_text())["toolkits"].items()}
    by_id = {m["id"]: m for m in exp["members"]}
    digests = {f"{t}/{m}/{lv}": cases.digest(cases.content(study, by_id[m], t, lv, arguments[t][lv]))
               for t, m, lv in cases.planned(study, exp)}
    assert [line.split()[3] for line in lines[1:5]] == [d[:12] for d in digests.values()]
    rows = {line.split()[0]: dict(zip(header, line.split())) for line in lines[7:]}
    for label, level_arg, points, nodes in (("stub/m1/medium", "2", "6", "15"), ("twin/m2/low", "1", "3", "7")):
        row = rows[label]
        assert row["digest"] == digests[label][:12]
        assert row["member.parameter_file_sha256"] == by_id[label.split("/")[1]]["parameter_file_sha256"][:12]
        assert (row["level_arg"], row["settings.points"], row["shared.nodes"]) == (level_arg, points, nodes)


def test_a_case_digest_is_of_its_content_and_not_of_names_or_spellings():
    member = {"id": "m1", "parameter_file": "m1.yaml", "parameter_file_sha256": "a" * 64,
              "request_file": "m1.request.yaml", "request_file_sha256": "b" * 64}
    study = {"study": "a-study/1", "title": "A study", "experiment": "experiment.yaml",
             "toolkits": {"stub": {"levels": {"low": {"tol": 2, "n": 300}}}}, "shared": {"low": {"nodes": 7}}}
    base = cases.digest(cases.content(study, member, "stub", "low", 1))
    renamed = copy.deepcopy(study)
    renamed.update(study="another-study/2", title="Another study", experiment="elsewhere/experiment.yaml")
    renamed["toolkits"]["stub"]["levels"] = {"coarse": renamed["toolkits"]["stub"]["levels"].pop("low")}
    renamed["shared"] = {"coarse": renamed["shared"].pop("low")}
    moved = {**member, "id": "m9", "parameter_file": "elsewhere/m9.yaml", "request_file": "elsewhere/m9.request.yaml"}
    assert cases.digest(cases.content(renamed, moved, "stub", "coarse", 1)) == base
    spelled = copy.deepcopy(study)
    spelled["toolkits"]["stub"]["levels"]["low"]["tol"] = 2.0
    assert cases.digest(cases.content(spelled, member, "stub", "low", 1.0)) == base
    changed = copy.deepcopy(study)
    changed["toolkits"]["stub"]["levels"]["low"]["n"] = 301
    assert cases.digest(cases.content(changed, member, "stub", "low", 1)) != base
    assert cases.digest(cases.content(study, member, "stub", "low", 2)) != base


def add_member_the_experiment_lacks(study, registry):
    study["members"] = ["m1", "m9"]


def add_toolkit_the_registry_lacks(study, registry):
    study["toolkits"]["ghost"] = copy.deepcopy(study["toolkits"]["twin"])


def add_toolkit_on_contract_two(study, registry):
    registry["toolkits"]["solver"] = {"adapter": "stub_adapter.py", "contract": 2, "threads": 1}
    study["toolkits"]["solver"] = copy.deepcopy(study["toolkits"]["twin"])


def name_a_missing_program(study, registry):
    study["toolkits"]["twin"]["program"] = "missing.py"


def name_code_that_matches_nothing(study, registry):
    study["toolkits"]["twin"]["code"] = ["nothing/*.py"]


def name_no_level_in_force(study, registry):
    del study["level"]


def name_a_level_in_force_without_settings(study, registry):
    study["toolkits"]["twin"]["level"] = "medium"


def give_settings_at_an_undeclared_level(study, registry):
    study["toolkits"]["stub"]["levels"]["high"] = {"shift": 0.0, "points": 12}


def give_settings_at_a_level_the_registry_lacks(study, registry):
    study["toolkits"]["twin"]["levels"]["medium"] = {"shift": 0.0, "points": 6}


def leave_the_level_in_force_out_of_shared(study, registry):
    del study["shared"]["low"]


def add_a_key_the_schema_lacks(study, registry):
    study["toolkits"]["twin"]["grid"] = 3


PROBLEMS = {
    "a member the experiment lacks": (add_member_the_experiment_lacks, "the experiment has no member m9"),
    "a toolkit the registry lacks": (add_toolkit_the_registry_lacks, "ghost is not in the registry file"),
    "a toolkit on contract 2": (add_toolkit_on_contract_two, "solver is on contract 2"),
    "a program that is not a file": (name_a_missing_program, "twin: program: no file missing.py"),
    "a code pattern that matches no file": (name_code_that_matches_nothing, "twin: code: no file matches nothing/*.py"),
    "no level in force": (name_no_level_in_force, "twin: no level in force"),
    "a level in force without settings": (name_a_level_in_force_without_settings,
                                          "twin: the level in force, medium, is not among its levels"),
    "settings at a level the experiment does not declare": (give_settings_at_an_undeclared_level,
                                                            "stub: levels: high is not one of the experiment's levels"),
    "settings at a level the registry gives no argument for": (give_settings_at_a_level_the_registry_lacks,
                                                               "the registry file gives twin no argument for medium"),
    "shared settings without the level in force": (leave_the_level_in_force_out_of_shared,
                                                   "shared: no settings for low, the level in force of twin"),
    "a key the schema does not know": (add_a_key_the_schema_lacks, "'grid' was unexpected"),
}


@pytest.mark.parametrize(("edit", "said"), list(PROBLEMS.values()), ids=list(PROBLEMS))
def test_a_study_with_a_problem_is_refused_with_a_message_naming_it(tmp_path, edit, said):
    model = make_study(tmp_path)
    study, registry = yaml.safe_load(model["study"].read_text()), yaml.safe_load(model["registry"].read_text())
    edit(study, registry)
    write(model["study"], study)
    write(model["registry"], registry)
    with pytest.raises(SystemExit, match="the study has problems") as refused:
        wg1core(model, "plan", str(model["study"]))
    assert said in str(refused.value)


def test_solve_writes_the_case_file_and_the_program_reads_it(tmp_path, capsys):
    model = make_study(tmp_path)
    capsys.readouterr()
    assert solve(model, "--members", "m1") == 0
    said = [line.split() for line in capsys.readouterr().out.splitlines() if line.split()[:1] in (["stub"], ["twin"])]
    m = manifest(model)
    assert [(j["toolkit"], j["member"], j["level"], j["status"]) for j in m["jobs"]] == [
        ("stub", "m1", "medium", "ok"), ("twin", "m1", "low", "ok")]
    assert sorted(said) == sorted([j["toolkit"], j["member"], j["level"], j["case_sha256"][:12], "ok"]
                                  for j in m["jobs"])
    assert m["study"] == {"name": "tiny-cases/1", "file": "schemas/experiments/tiny/study.yaml",
                          "sha256": canonical.model_hash(cases.load(model["study"]))}
    assert [member["id"] for member in m["members"]] == ["m1"]
    assert m["levels"] == ["low", "medium"] and m["toolkits"]["stub"]["adapter"] == "harness/case_program.py"
    d = model["out"] / "stub" / "m1" / "medium"
    case = json.loads((d / "case.json").read_text())
    assert list(case) == ["format", "case_sha256", "names", "files", *cases.CONTENT]
    assert case["case_sha256"] == cases.digest({k: case[k] for k in cases.CONTENT}) == m["jobs"][0]["case_sha256"]
    assert case["names"] == {"study": "tiny-cases/1", "experiment": "tiny/1", "toolkit": "stub", "member": "m1",
                             "level": "medium"}
    assert case["files"] == {"parameter_file": "schemas/experiments/tiny/m1.yaml",
                             "request_file": "schemas/experiments/tiny/m1.request.yaml"}
    assert isinstance(case["settings"]["points"], int) and isinstance(case["settings"]["shift"], float)
    received = json.loads((d / "received.json").read_text())
    argv = received["argv"]
    assert "--level" not in argv and Path(argv[argv.index("--case") + 1]).resolve() == (d / "case.json").resolve()
    assert (received["level_arg"], received["settings"], received["shared"]) == (2, {"shift": 0.0, "points": 6},
                                                                                {"nodes": 15})


def test_a_second_solve_skips_and_a_change_runs_again_only_what_it_touches(tmp_path):
    model = make_study(tmp_path)
    assert solve(model, "--members", "m1") == 0
    assert solve(model, "--members", "m1") == 0
    assert skipped(model) == {"stub/m1/medium": "yes", "twin/m1/low": "yes"}
    study = yaml.safe_load(model["study"].read_text())
    study["toolkits"]["twin"]["levels"]["low"]["shift"] = 0.001
    write(model["study"], study)
    assert solve(model, "--members", "m1", "--replace") == 0
    assert skipped(model) == {"stub/m1/medium": "yes", "twin/m1/low": "no"}
    (model["root"] / "harness" / "case_helpers.py").write_text("OFFSET = 0.0  # changed\n")
    assert solve(model, "--members", "m1") == 0
    assert skipped(model) == {"stub/m1/medium": "no", "twin/m1/low": "yes"}
    case_file = model["out"] / "twin" / "m1" / "low" / "case.json"
    case_file.unlink()
    assert solve(model, "--members", "m1") == 0
    assert skipped(model) == {"stub/m1/medium": "yes", "twin/m1/low": "no"} and case_file.is_file()
    program = model["root"] / "harness" / "case_program.py"
    program.write_text(program.read_text() + "# changed\n")
    assert solve(model, "--members", "m1") == 0
    assert skipped(model) == {"stub/m1/medium": "no", "twin/m1/low": "no"}


def test_an_edited_study_does_not_replace_a_solution_unless_asked(tmp_path):
    model = make_study(tmp_path)
    assert solve(model, "--members", "m1") == 0
    before = {p: p.read_bytes() for p in model["out"].rglob("*") if p.is_file()}
    held = json.loads((model["out"] / "twin" / "m1" / "low" / "case.json").read_text())["case_sha256"]
    study = yaml.safe_load(model["study"].read_text())
    study["toolkits"]["twin"]["levels"]["low"]["shift"] = 0.001
    write(model["study"], study)
    with pytest.raises(SystemExit, match=rf"another case's solution for twin/m1/low \(held {held[:12]}, planned "):
        solve(model, "--members", "m1")
    assert {p: p.read_bytes() for p in model["out"].rglob("*") if p.is_file()} == before  # nothing ran
    other = tmp_path / "other-run"
    assert wg1core(model, "solve", str(model["study"]), "--members", "m1", "--out", str(other)) == 0
    assert solve(model, "--members", "m1", "--replace") == 0
    assert json.loads((model["out"] / "twin" / "m1" / "low" / "case.json").read_text())["case_sha256"] != held


def test_a_job_run_again_leaves_nothing_of_its_earlier_run_beside_a_failure(tmp_path):
    model = make_study(tmp_path)
    assert solve(model, "--members", "m1") == 0
    d = model["out"] / "stub" / "m1" / "medium"
    assert {"results.json", "settings.yaml", "methods.yaml", "received.json"} <= {p.name for p in d.iterdir()}
    (model["root"] / "harness" / "case_helpers.py").write_text("raise SystemExit('broken')\n")  # in stub's code alone
    assert solve(model, "--members", "m1") == 1
    assert sorted(p.name for p in d.iterdir()) == ["adapter.log", "case.json", "job.json", "record.json"]
    assert json.loads((d / "job.json").read_text())["status"] == "failed"


def test_the_jobs_a_solve_does_not_run_stay_listed(tmp_path, capsys):
    model = make_study(tmp_path)
    assert solve(model) == 0
    first = manifest(model)
    assert solve(model, "--members", "m1") == 0
    m = manifest(model)
    listed = {f"{j['toolkit']}/{j['member']}/{j['level']}": j.get("kept_from") for j in m["jobs"]}
    assert listed == {"stub/m1/medium": None, "twin/m1/low": None,
                      "stub/m2/medium": first["started"], "twin/m2/low": first["started"]}
    assert [member["id"] for member in m["members"]] == ["m1", "m2"] and set(m["toolkits"]) == {"stub", "twin"}
    by_name = {f"{j['toolkit']}/{j['member']}/{j['level']}": j for j in first["jobs"]}
    assert all(j["case_sha256"] == by_name[k]["case_sha256"] and j["run_sha256"] == by_name[k]["run_sha256"]
               for k, j in ((f"{j['toolkit']}/{j['member']}/{j['level']}", j) for j in m["jobs"]))
    assert solve(model, "--toolkits", "twin", "--members", "m1") == 0  # a kept job keeps the start it was first listed
    assert {j["kept_from"] for j in manifest(model)["jobs"] if "kept_from" in j} == {first["started"]}
    capsys.readouterr()
    assert wg1core(model, "find", "stub/m2/medium", "--in", str(model["out"])) == 0
    assert capsys.readouterr().out.splitlines()[0].split()[2:5] == ["stub", "m2", "medium"]
    assert wg1core(model, "verify", str(model["out"])) == 0
    assert len(json.loads((model["out"] / "verification.json").read_text())) == 4
    # an earlier manifest of another study keeps nothing, and says so
    other = manifest(model)
    other["study"]["name"] = "another/1"
    (model["out"] / "manifest.json").write_text(json.dumps(other))
    capsys.readouterr()
    assert solve(model, "--members", "m1") == 0
    assert "note: 2 jobs of the earlier manifest" in capsys.readouterr().out
    assert [j["member"] for j in manifest(model)["jobs"]] == ["m1", "m1"]


def test_a_code_pattern_that_matches_a_folder_enters_only_its_files(tmp_path):
    model = make_study(tmp_path)
    harness = model["root"] / "harness"
    (harness / "helpers").mkdir()
    (harness / "helpers" / "a.py").write_text("A = 1\n")
    study = yaml.safe_load(model["study"].read_text())
    study["toolkits"]["twin"]["code"] = ["*"]
    write(model["study"], study)
    assert wg1core(model, "plan", str(model["study"])) == 0
    assert solve(model, "--toolkits", "twin", "--members", "m1") == 0
    tk = runner.case_toolkit(runner.Model(model["registry"]), "twin", study["toolkits"]["twin"])
    assert (harness / "case_helpers.py").resolve() in tk["code"] and all(f.is_file() for f in tk["code"])


def test_find_finds_a_case_by_its_digest_and_by_its_name_without_running_anything(tmp_path, capsys, monkeypatch):
    model = make_study(tmp_path)
    model["out"] = model["registry"].parent / "runs" / "study-tiny-cases-1"  # the default folder of a study's run
    assert wg1core(model, "solve", str(model["study"])) == 0
    job = manifest(model)["jobs"][2]
    assert job["dir"] == "harness/runs/study-tiny-cases-1/twin/m1/low"
    monkeypatch.setattr(runner, "execute", lambda *a, **k: pytest.fail("find ran a program"))
    capsys.readouterr()
    for query in (job["case_sha256"][:8], job["run_sha256"][:10].upper(), "twin/m1/low"):
        for where in ((), ("--in", str(model["out"]))):
            assert wg1core(model, "find", query, *where) == 0
            found = capsys.readouterr().out.splitlines()
            assert len(found) == 2 and found[0].split() == [job["case_sha256"][:16], job["run_sha256"][:16], "twin",
                                                            "m1", "low", "ok", job["dir"]]
    assert wg1core(model, "find", "twin/m9/low") == 1
    with pytest.raises(SystemExit, match="first 8 or more hexadecimal digits"):
        wg1core(model, "find", job["case_sha256"][:7])


def test_find_skips_a_manifest_that_is_not_json_and_reads_the_other_runs(tmp_path, capsys):
    model = make_study(tmp_path)
    runs = model["registry"].parent / "runs"
    model["out"] = runs / "study-tiny-cases-1"
    assert solve(model, "--toolkits", "twin", "--members", "m1") == 0
    (runs / "junk").mkdir()
    (runs / "junk" / "manifest.json").write_text("not json")
    capsys.readouterr()
    assert wg1core(model, "find", "twin/m1/low") == 0
    found = capsys.readouterr().out.splitlines()
    assert found[0].startswith("skipped harness/runs/junk/manifest.json: not JSON")
    assert found[1].split()[2:] == ["twin", "m1", "low", "ok", "harness/runs/study-tiny-cases-1/twin/m1/low"]
    assert found[2].startswith("1 job matches twin/m1/low in 1 study run")


def test_verify_and_compare_read_a_study_run_from_its_manifest(tmp_path, monkeypatch):
    model = make_study(tmp_path)
    model["out"] = model["registry"].parent / "runs" / "study-tiny-cases-1"  # inside the repository, as a model's are
    assert wg1core(model, "solve", str(model["study"])) == 0
    monkeypatch.setattr(runner, "plan_jobs", lambda *a, **k: pytest.fail("a study run was planned again"))
    triples = [(j["toolkit"], j["member"], j["level"]) for j in manifest(model)["jobs"]]
    assert wg1core(model, "verify", str(model["out"])) == 0
    verdicts = json.loads((model["out"] / "verification.json").read_text())
    assert [(v["toolkit"], v["member"], v["level"]) for v in verdicts] == triples
    assert {v["status"] for v in verdicts} == {"ok"}
    assert wg1core(model, "compare", str(model["out"])) == 0
    report = json.loads((model["out"] / "comparison.json").read_text())
    assert [(e["toolkit"], e["member"], e["level"]) for e in report["reference"]] == triples
    checks = {c["id"]: c["verdict"] for c in report["checks"]}
    assert checks == {"kinks_agree": "pass", "rules_converge": "not applicable"}
    fields = json.loads((model["out"] / "twin" / "m1" / "low" / "record.json").read_text())["extensions"]["sce-wg-1"]
    assert fields["verification"] == {"verdict": "verified"} and fields["comparison"]["status"] == "computed"


def test_verify_compare_and_find_read_a_copied_study_run_where_it_now_is(tmp_path, capsys):
    model = make_study(tmp_path)
    assert solve(model, "--members", "m1") == 0
    original = {p: p.read_bytes() for p in model["out"].rglob("*") if p.is_file()}
    copied = tmp_path / "copied-run"
    shutil.copytree(model["out"], copied)
    assert wg1core(model, "verify", str(copied)) == 0
    assert wg1core(model, "compare", str(copied)) == 0
    assert {p: p.read_bytes() for p in model["out"].rglob("*") if p.is_file()} == original
    for d in (copied / "stub" / "m1" / "medium", copied / "twin" / "m1" / "low"):
        fields = json.loads((d / "record.json").read_text())["extensions"]["sce-wg-1"]
        assert fields["verification"] == {"verdict": "verified"} and (d / "comparison.json").is_file()
    capsys.readouterr()
    assert wg1core(model, "find", "twin/m1/low", "--in", str(copied)) == 0
    assert capsys.readouterr().out.splitlines()[0].split()[-1] == str((copied / "twin" / "m1" / "low").resolve())


def test_a_case_record_carries_its_digests_under_draft_ten_and_a_draft_nine_record_still_validates(tmp_path):
    model = make_study(tmp_path)
    assert solve(model, "--members", "m1") == 0
    d = model["out"] / "twin" / "m1" / "low"
    record = json.loads((d / "record.json").read_text())
    fields = record["extensions"]["sce-wg-1"]
    fingerprint = json.loads((d / "job.json").read_text())["fingerprint"]
    assert fields["case"] == {"sha256": json.loads((d / "case.json").read_text())["case_sha256"],
                              "run_sha256": canonical.model_hash(fingerprint)}
    assert fields["case"]["run_sha256"] == manifest(model)["jobs"][1]["run_sha256"]
    assert "contract" not in fields and [i["path"] for i in fields["inputs"]] == ["case.json"]
    assert record["script"] == fields["adapter"]["path"] == "harness/case_program.py"
    assert record["$schema"] == records.MODEL_SCHEMA_ID and records.MODEL_SCHEMA_ID.endswith("/0.1.0-draft.10.json")
    records.validate(record)
    ninth = records.MODEL_SCHEMA_ID.replace("/0.1.0-draft.10.json", "/0.1.0-draft.9.json")
    with pytest.raises(ValueError, match="case"):
        records.validate({**record, "$schema": ninth}, ninth)
    out = tmp_path / "experiment-run"
    assert wg1core(model, "run", str(model["experiment"]), "--toolkits", "stub", "--levels", "low",
                   "--out", str(out)) == 0
    earlier = json.loads((out / "stub" / "m1" / "low" / "record.json").read_text())
    records.validate({**earlier, "$schema": ninth}, ninth)

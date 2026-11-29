# The core

What every canonical model's repository shares, as a package it pins: the runner, the execution records, the
canonical serialization and hash, the shock laws and the experiment checker, with the validators of an experiment
file, of an execution record and of a registry entry as its data. The apparatus it belongs to is
[`../apparatus.md`](../apparatus.md); the documents of what it implements are [`../schemas/experiments.md`](../schemas/experiments.md),
[`../schemas/execution-record.md`](../schemas/execution-record.md) and [`../schemas/shock-laws.md`](../schemas/shock-laws.md).

The package is under the Apache License 2.0 (`LICENSE`), as HARK is.

## Pinning it

A model repository adds the package at a tag of this repository, with uv's subdirectory syntax:

```sh
uv add "wg1-core @ git+https://github.com/econ-ark/sce-wg-1@v0.2.0#subdirectory=core"
```

and runs it as `uv run wg1core ...`. The package's version is in `wg1core/__init__.py` and `pyproject.toml`; the
records name it and, when the package was installed from git, the commit it was installed from, read from the
installation's own metadata, since the version alone does not identify a development commit. The package needs
Python 3.11 or later, so that it can be installed in every adapter's environment, whose adapters read the model
through it.

## Versions

- **0.2.0**, 2026-11-27: an adapter started by the command its registry entry states, in any language; the
  contract's second form, in which the adapter writes the toolkit's solution, given the level's suggestions, and the
  model's bench measures it outside the toolkit's container, with draft 9 of the registry schema; levels named by the
  experiment; the law `JumplessTruncatedLogNormal` and the floor kind `linear`. A model repository whose adapters write
  the results file themselves runs unchanged, its registered records still valid.
- **0.1.0**, 2026-11-20, the tag at the working group's d66f54b: the runner, the experiments' checker, the comparator
  with the reference as its own kind and an experiment's own metrics, the status reader, and draft 8 of the registry
  schema.

## What a model repository gives it

A registry file, `harness/toolkits.yaml` by default, read by every command. It names the toolkits and, under `model`,
what the core needs of the repository; every path is relative to the file, except inside the verifier's command,
which runs from the repository's root and names its paths from there.

```yaml
model:
  results_schema: ../schemas/bst/results.schema.json          # the family's results schema, which `reports` and checks resolve in
  anchors: ../ontologies/buffer-stock-models/bst-anchors.txt   # optional: the source page's anchors an experiment may cite
  experiments: ../schemas/bst/experiments                      # optional: where `list` looks for */experiment.yaml
  verifier: [uv, run, --project, harness, --frozen, python, schemas/checker/check.py, "{member}", --verify-results, "{results}"]
                                                               # optional: the command that verifies one results file, run from the
                                                               # repository's root with its paths written from there, `{member}` and
                                                               # `{results}` replaced by absolute paths; its exit status is the
                                                               # verdict; without it the results schema's validation is
  registry_dir: runs.registry                                  # optional: where `register` writes; this is the default
  identity: [parameter_file_sha256, request_file_sha256]       # optional: results-file keys a job's file and its reference must agree on
  solution_schema: ../schemas/bst/solution.schema.json         # optional: what an adapter on contract 2 writes, checked after its solve
  suggestions_schema: ../schemas/bst/suggestions.schema.json   # optional: what an experiment may suggest, checked with the experiment
  bench:                                                       # needed by an adapter on contract 2: the model's bench, which measures its solutions
    script: bench/bench.py                                     #   run as: <script> <parameter file> --request <file> --solution <job folder>
    code: [../schemas/checker/*.py]                            #     --bench <bench.yaml> --out <job folder>, writing results.json
    environment: .                                             #   its uv project, on the host; `command` may state other words, {script} among them
toolkits:
  hark:
    adapter: adapters/hark/adapter.py          # the adapter contract: <adapter> <parameter file> --out <dir> --level <n> --request <file>
    # command: [python, "{adapter}"]           # optional: the words that start the adapter, {adapter} once among them; the default
                                               # is shown, and stating any command puts it in the jobs' fingerprints
    code: [adapters/common.py, adapters/hark/adapter.py, ../schemas/checker/*.py]   # what a run's output depends on besides the environment
    environment: adapters/hark/env             # the adapter's own: pyproject.toml, uv.lock, .python-version, Dockerfile
    stone: ../rosetta/hark.md
    levels: {low: 1, medium: 2, high: 3}       # the adapter's --level for each named level
    threads: 2                                 # the cap on each job's BLAS and OpenMP threads
    kind: numerical                            # optional: exact for an entry that evaluates a closed form; numerical when left out
  dolo:                                        # an adapter on contract 2: <adapter> <parameter file> --out <dir> --suggest <file> --request <file>
    adapter: adapters/dolo/adapter.py
    contract: 2                                # it writes solution.json, methods.yaml and settings.yaml; the bench writes results.json
    code: [adapters/dolo/adapter.py]           # no levels: the experiment names them, with what it suggests at each
    environment: adapters/dolo/env
    threads: 2
```

An adapter's **command** is used as it is given, on the host and in the container. A command whose first word is
`python` runs in the adapter's uv project, as `python <adapter>` always has; any other runs as it is written, so that
an adapter may be in any language. An entry that states no command keeps the fingerprint it had before commands could
be stated.

An adapter's **contract** has two forms. On the first, the default, the adapter is given the level's argument from its
`levels` and writes the results file itself. On the second it is given the level's suggestions, which the experiment
states in the model's own terms, as a file, `suggestions.yaml`, and writes the toolkit's solution, `solution.json`,
with its method and settings files, the settings saying which suggestions the toolkit took, adapted or declined, or,
for an exact entry, which has no settings, that none applies (`not_applicable`). The
model's bench then measures the solution on the host, in the harness's environment and outside the container, given
its settings at the level from the experiment as `bench.yaml`, and writes the results file. Each step has its own
fingerprint and record, so a change to the bench measures every job again without solving one again, and a change to
the suggestions solves again.

`anchors` names BST's anchors file, or a file for each key of an experiment's `sources`: `anchors: {bst:
../ontologies/buffer-stock-models/bst-anchors.txt, <key>: <file>}`. An experiment's anchors for a source are checked
against that source's file; a source with no file, or whose file is not there, is not checked.

An entry's kind says how it obtains its solution ([`../schemas/experiments.md`](../schemas/experiments.md), "Kinds and
roles"). The run's manifest and every record the runner writes carry it, and the comparator sets only numerical
entries beside one another and along their levels. An entry stated to be exact has its kind in its jobs' fingerprints, so stating
it reruns that entry; a numerical entry's fingerprint is what it was before entries had kinds.

The repository's root is the git top level of the registry file's folder; the records are written against it. Every
record names the repository by its remote, `origin` normalized to its https form, so a clone whose origin is a local
path is refused before anything runs, until its origin is set. Under GitHub Actions a record's `where.ci` names the
run: the provider, the run's identifier and the address of the attempt that ran, read from the service's own
variables, since the runner's host name is a throwaway.

## The commands

```sh
wg1core list
wg1core run <experiment.yaml> --toolkits hark,dolo [--levels low,medium] [--members <id>,...] [--jobs 8] \
    [--out <run folder>] [--runtime uv|docker] [--cpus 2] [--memory 8g] [--wall-seconds 3600]
wg1core verify <run folder>
wg1core compare <run folder>
wg1core register <run folder>
wg1core status
wg1core plan <study.yaml> [--toolkits hark,quantecon-egm] [--members <id>,...]
wg1core solve <study.yaml> [--toolkits hark,quantecon-egm] [--members <id>,...] [--jobs 8] [--out <run folder>] \
    [--replace] [--runtime uv|docker] [--cpus 2] [--memory 8g] [--wall-seconds 3600]
wg1core find <digest's first 8 or more hex digits | toolkit/member/level> [--in <folder>] ...
```

- **`run`** checks the experiment with the model's results schema and anchors and refuses one with problems, then runs
  one job for each toolkit, member and level, in parallel. With `--runtime uv`, the default, each job runs in the
  adapter's uv project on this machine; with `--runtime docker`, each toolkit's image is built first from the Dockerfile
  in its environment directory, its build record written, and each job runs under the container contract: the
  repository mounted read-only at `/src`, the job's folder at `/out`, no network, the thread cap, a scratch `/tmp` for
  what the toolkit caches, and the processor, memory and wall-time caps given. A job writes into
  `<run folder>/<toolkit>/<member>/<level>/`, the folder named for the level and never for its position: the adapter's files, its log, `job.json` with the fingerprint of
  everything the output depends on, and `record.json`, its execution record. A job whose fingerprint is unchanged and
  whose results file exists is skipped. A job of an adapter on contract 2 is solved and then measured: the folder
  holds the suggestions and the bench's settings it was given, the solution, the bench's log and `measure.json`, the
  measure step's record, besides, and each step is skipped when its own fingerprint is unchanged. `manifest.json`
  names every hash.
- **`verify`** runs the model's verifier on every results file, or validates it against the results schema when the
  model names none, checks that each carries the experiment's `reports`, writes `verification.json`, and fills each
  record's verdict: the job's, or its measure step's under contract 2.
- **`compare`** evaluates the experiment's checks on the run's results files, each with a verdict of pass, fail, not
  applicable or error, among them the checks that hold the entries of one kind to a member's reference; and it reports
  every job's distances from its member's reference on the experiment's quantities, with where the largest sits and
  the reference's own error beside each, and no verdict. An entry's kind is the run's own, read from its manifest. A
  metric is one of the core's three or one the experiment defines; a metric defined as a function of the model's
  repository is imported and run by this command. A comparison that cannot be computed for a member that
  pins a reference, the reference not loading, not agreeing with the job's file on the model's identity keys, or a
  quantity not comparable, is an error. It writes `comparison.json` and `comparison.md` in the run folder, a report in
  each job's folder, and each record's comparison block; its exit status is the checks' and the errors', never a
  distance's. The levels are ordered as the experiment lists them.
- **`register`** copies a run's records into the registry folder, `<registry_dir>/<stamp>_<experiment>/`, one file per
  job, two for a job on contract 2 (its solve and its measure, `..._measure.json`), and one per build, validating each
  against `wg1core/schemas/runs.registry.schema.json`.
- **`status`** runs nothing. It prints what the repository holds: for each experiment and toolkit, the run of record
  the repository names and what that run's records say, as the next section describes. Its exit status is nonzero
  when the file of runs of record, or a record of a run it names, has a problem.
- **`plan`** reads a study: a file beside an experiment, checked by `wg1core/schemas/study.schema.json`, that names
  the toolkits that run the experiment, each toolkit's settings at each of the experiment's levels, the settings every
  toolkit's case holds at a level (`shared`), and the level in force, the level whose settings a toolkit uses for
  every member: the study's `level`, or the toolkit's own. A study compiles to cases, one for each toolkit and member
  at the toolkit's level in force. A case's digest is the canonical hash of what the case states: the toolkit's name,
  the registry file's argument for the level, the member's and the request's hashes as the experiment pins them, the
  settings and the shared settings; names and paths do not enter it. `plan` refuses a study with problems and prints
  each case with its digest and a table of what varies among the cases, writing nothing.
- **`solve`** runs a study's cases as `run` runs jobs, in `<run folder>/<toolkit>/<member>/<level>/`, by default under
  `runs/study-<study>` beside the registry file. A case's job runs the program the study names for the toolkit in
  `program`, relative to the registry file's folder as an adapter is, or the toolkit's adapter where it names none,
  with the case form of the adapter's command,
  `<parameter file> --out <job folder> --case <job folder>/case.json --request <request file>`, after the runner has
  written `case.json`, the case with its digest, into the job's folder. The program and the files the study names in
  `code` enter the job's fingerprint beside the case's digest, and a job whose fingerprint is unchanged is skipped.
  A job whose folder holds another case, as after the study was edited, is refused before anything runs: `--replace`
  solves the planned case in its place, and `--out` solves it in another folder. A job that runs again starts from an
  empty folder, so that nothing of its earlier run is left beside a failed one.
  The manifest names the study and each job's case digest and run digest, the canonical hash of its fingerprint, and
  keeps the earlier manifest's jobs that the solve did not run, each marked `kept_from`, so that solving some of a
  study's toolkits or members leaves the others listed; `verify` and `compare` take a study run's jobs from it, and
  each job's record carries both digests (the registry schema's draft 10).
- **`find`** prints the jobs of study runs that a case or run digest's first 8 or more hexadecimal digits, or a
  `toolkit/member/level` name, picks out, read from the manifests under each `--in` folder (by default `runs` beside
  the registry file): both digests, the names, the job's status and its folder. It runs nothing, and its exit status
  is 1 when nothing matches.

## The runs of record and the status table

A registry folder holds every run that was registered. Which of them is the measurement is the repository's to say,
in one file, `runs-of-record.yaml` in the registry folder:

```yaml
runs_of_record:
  - experiment: restrained-limit/1               # the experiment's name
    toolkit: hark                                # as the registry file spells it
    mode: markov                                 # only where the toolkit's records carry a mode of solution
    run: 2026-11-05T02-25_restrained-limit-1     # a folder of the registry
```

The file names the run and states nothing else, since everything else is in the run's records. A run of record is
made from a clean tree, since a finding is not made from a dirty run ([the records' document](../schemas/execution-record.md));
the reader notes one that was not.

`wg1core/status.py` reads the registry file, the experiments, the registry's records and that file, and reports one
row for every toolkit of the registry file on every experiment the repository holds. A row with a run of record
gives the repository's commit, the toolkit's version, whether the run was in a container, the members and levels it
covers, the draft of the registry schema its records name and whether they validate under it, the verification's
verdicts, and the largest distance from the reference at each level with the reference's error beside it. It notes
a run from a tree with uncommitted changes, a job that did not end cleanly, an experiment whose hash is no longer the
run's, and a newer run of the same toolkit on the same experiment. A row without one says so. A record is checked
against the draft of the schema it names: the core's own, or an earlier draft that a published core wrote, which the
core keeps in [`wg1core/schemas/earlier/`](wg1core/schemas/earlier/). A record written under a draft the core does
not hold is reported as unchecked, never as invalid. No row carries a score, a rank or a duration.

The same report is a canonical model's row in the status table of REMARK's catalog. `remark status` pulls each
cataloged repository at its tag and asks a reader, chosen by the kind of unit the repository declares, what it
holds. A canonical model's repository declares its kind in the front matter of its `REMARK.md`:

```yaml
kind: canonical-model
```

and this package offers the reader for that kind, `wg1core.status:read`, as an entry point in the group
`remark.status`, so that REMARK finds it wherever both packages are installed. The core imports nothing of REMARK's.

## The modules

| module | what it does |
|---|---|
| `runner` | the commands above |
| `records` | the records: the repository's state from git, the environment's hash over what git records, the machine, the stamps and durations, the validation |
| `canonical` | the strict YAML subset, the canonical serialization and the hash that identifies a model |
| `laws` | the shock laws a parameter file states, with their moments in closed form and their counterparts in the stage files' language ([shock distributions](https://bellman.io/Bellman-Sym/reference/laws/)) |
| `experiment` | experiment files and what their validator cannot say |
| `metrics` | the distance between two files' numbers: the core's three metrics, and those an experiment defines |
| `comparator` | the experiment's checks evaluated on a run, and every job's distance from its member's reference |
| `status` | what a repository holds, its runs of record with what their records say; REMARK's reader for the kind `canonical-model` |
| `schemas/` | `experiment.schema.json`, `execution-record.schema.json`, `runs.registry.schema.json` |

The tests, `tests/test_core.py` and `tests/test_status.py`, build a tiny model repository of their own and run
everything on it:

```sh
uv run --project core --with pytest pytest -q core/tests
```

# SCE Working Group 1: Language and Semantics

Working Group 1 of the Society for Computational Economics develops formal specifications of dynamic economic models and their solution and estimation methods. For the models it takes up, the group fixes a canonical definition of each that is exact in this sense: every valid solution method, given unbounded computation, converges to the same solution as every other. The group was formed at CEF 2026 in Venice and works with [Econ-ARK](https://econ-ark.org) and [QuantEcon](https://quantecon.org).

[Working group website](https://econ-ark.github.io/sce-wg-1/)

## Projects

- [Project A: Semantics of Economic Models](https://econ-ark.github.io/sce-wg-1/project-a.html)
- [Project B: Baseline Model Library](project-b/README.md), with the [Community Library](https://quantecon.github.io/community-library/), the ontologies and the toolkit comparison

## Folders

| folder | contents |
|---|---|
| [`project-a/`](project-a/) | the special issue proposal and the literature review behind it |
| [`project-b/`](project-b/) | the ontologies and the toolkit comparison |
| [`docs/`](docs/) | the website, with the [primer on semantic ontologies](docs/semantic-ontology-primer/deck.md) |
| [`meetings/`](meetings/) | the sources of the meeting slides |
| [`dev/`](dev/) | the scripts and the LaTeX template that build and preview the website |

The [change log](CHANGELOG.md) lists the main changes.

## Website

GitHub Pages publishes the site through [`.github/workflows/publish.yml`](.github/workflows/publish.yml) after each push to `main`. The landing page comes from [`docs/index.html`](docs/index.html); the Project A page and PDF are generated from [`project-a/special-issue/special-issue-proposal.md`](project-a/special-issue/special-issue-proposal.md) — build instructions are in [`project-a/special-issue/README.md`](project-a/special-issue/README.md).

## Participation

The repository and issue tracker are public. Membership is by invitation. Use the issue tracker for questions or expressions of interest.

## Contacts

Matt McKay (QuantEcon;
[github.com/mmcky](https://github.com/mmcky)) and Akshay Shanker
(Econ-ARK; a.shanker@unsw.edu.au ·
[github.com/akshayshanker](https://github.com/akshayshanker)) co-chair
the group.

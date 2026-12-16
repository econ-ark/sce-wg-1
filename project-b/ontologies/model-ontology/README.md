# Model ontology

This note is a suggested classification of dynamic economic models for the working group's
[Project B](../../README.md) and its [Community Library](https://quantecon.github.io/community-library/) of baseline
models.

The classification is primarily on how the model sits within the literature. 

The classification has three levels:
- areas
- model families
- individual models. Each model family lists the papers assigned to it.

**Status: draft, version 0.1.0-draft.1.** A proposal for the working group to discuss.

## Levels

| Level | Definition | Authority | Example |
|---|---|---|---|
| Area | A group of related model families. | The working group decides the areas. | Incomplete-markets general equilibrium |
| Model family | A collection of papers on one economic environment. | The working group assigns papers to families. | Krusell–Smith |
| Individual model | One exact specification with one calibration, drawn from the papers of its family. | The contributor writing the [model description](https://github.com/QuantEcon/community-library/blob/main/CONTRIBUTING.md#proposing-a-model) judges how the model draws on the papers, and the working group reviews the description. | A Krusell–Smith model following Auclert et al. (2021); Aiyagari as in Aiyagari (1994), as interpreted by the contributor; an Aiyagari–Huggett model with labour income |

Each solution solves one individual model, and toolkits are compared on that model. The working group's
[vocabulary](../../toolkit-comparison/vocabulary.md) uses *family* in another sense, for a versioned template of models.

## Guidelines

These guidelines are rough, and the working group may change them. The features that separate one family from another
remain open.

- A paper may be assigned to more than one family. Auclert et al. (2021) is assigned to Krusell–Smith and to HANK.
- A family may hold several individual models, and the details of one need not all come from one paper. Krusell and
  Smith (1998) and Auclert et al. (2021) differ in the idiosyncratic process, and both belong to the Krusell–Smith
  family. The Community Library does not decide which process a Krusell–Smith model uses.

## Areas, families and papers

Full citations are in [references.md](references.md).

### Consumption–saving (no equilibrium)

| Family | Papers |
|---|---|
| Income fluctuation problem | Schechtman and Escudero (1977); Deaton (1991); Li and Stachurski (2014); Ma, Stachurski and Toda (2020) |
| Buffer-stock saving | Carroll (1992, 1997); Carroll and Shanker, *Theoretical Foundations of Buffer Stock Saving* |
| Retirement choice | Iskhakov, Jørgensen, Rust and Schjerning (2017) |
| Durables or housing with continuous adjustment | Druedahl (2021) |
| Durables or housing with discrete adjustment | Fella (2014) |

### Firm dynamics

| Family | Papers |
|---|---|
| Hopenhayn | Hopenhayn (1992); Hopenhayn and Rogerson (1993) |

### Incomplete-markets general equilibrium

| Family | Papers |
|---|---|
| Aiyagari–Huggett | Huggett (1993); Aiyagari (1994); Huggett (1997) |
| Krusell–Smith | Krusell and Smith (1998); Den Haan, Judd and Juillard (2010); Auclert et al. (2021), Appendix B.1; Cao (2020) |
| HANK | Kaplan, Moll and Violante (2018); Auclert et al. (2021), Appendix B.2 (one asset) and Appendix B.3 (two assets) |
| Life-cycle HANK | Bardóczy, Savoia and Velásquez-Giraldo (2025) |

Three placements in this area rest on passages quoted in [references.md](references.md#passages).

- Huggett (1997) has no aggregate risk, and its dynamics are a deterministic path of aggregate capital. The path is a
  result reported for an Aiyagari–Huggett model and is not a separate model.
- In Krusell and Smith (1998) the transition probabilities of the idiosyncratic state depend on the aggregate state,
  and in Auclert et al. (2021) they do not. Auclert et al. present their model as Krusell and Smith's and record the
  difference in a footnote. Den Haan, Judd and Juillard (2010) add unemployment benefits to the 1998 model. In the
  environment of Cao (2020) the aggregate and idiosyncratic shocks follow a joint Markov process, which allows either
  case.
- Kaplan, Moll and Violante (2018) build the household side of their HANK model on "the standard
  Aiyagari-Huggett-İmrohoroğlu incomplete market model", so HANK is placed in this area.

### Representative agent (complete markets)

| Family | Papers |
|---|---|
| Real business cycle | To be assigned |
| Standard New Keynesian | To be assigned |
| Brock–Mirman growth | Brock and Mirman (1972) |

### Agent-based macroeconomics

| Family | Papers |
|---|---|
| Agent-based macro model | To be assigned |

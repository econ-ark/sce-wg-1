## Model classification

This note is a suggested classification of dynamic economic models for the working group's
Community Library of baseline models; [Project B](https://quantecon.github.io/community-library/).

The classification is primarily on how the model sits within the literature.

The classification has three levels:

| Level | Definition | Authority | Example |
|---|---|---|---|
| Study area | A general area of study, characterised by its economic subject, that groups related model classes. | The working group decides the areas. | Incomplete-markets general equilibrium |
| Model class | A particular group of models: a collection of papers on one economic environment. | The working group assigns papers to classes. | Aiyagari–Huggett; Krusell–Smith |
| Individual spec | A particular instantiation of a model: one exact specification, with its structure and one numerical calibration, drawn from the papers of its class. | The contributor writing the [model description](https://github.com/QuantEcon/community-library/blob/main/CONTRIBUTING.md#proposing-a-model) judges how the model draws on the papers, and the working group reviews the description. | A Krusell–Smith model following Auclert et al. (2021); Aiyagari as in Aiyagari (1994), as interpreted by the contributor; an Aiyagari–Huggett model with labour income |

Each solution in the model library solves one individual model, and toolkits are compared on that model.

- **One paper, several classes.** A paper may be assigned to more than one class. Auclert et al. (2021) is assigned to
  Krusell–Smith and to HANK, since it contains particular structures of the Krusell–Smith model class.
- **One class, several models.** A model class may hold several individual models, and the details of one need not all
  come from one paper. For example, Krusell and Smith (1998) and Auclert et al. (2021) differ in the idiosyncratic
  process, and both belong to the Krusell–Smith class. The Community Library does not decide which process a Krusell–Smith model uses.

## Areas, classes and papers

Full citations are in [references.md](references.md).

### Consumption–saving (no equilibrium)

| Class                                          | Papers                                                                                                  | Individual spec                                 |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------- | ----------------------------------------------- |
| Income fluctuation problem                     | Schechtman and Escudero (1977); Deaton (1991); Li and Stachurski (2014); Ma, Stachurski and Toda (2020) |                                                 |
| Buffer-stock saving                            | Carroll (1992, 1997); Carroll and Shanker, *Theoretical Foundations of Buffer Stock Saving*             | *Theoretical Foundations of Buffer Stock Saving* |
| Retirement choice                              | Iskhakov, Jørgensen, Rust and Schjerning (2017)                                                         |                                                 |
| Durables or housing with continuous adjustment | Druedahl (2021)                                                                                         |                                                 |
| Durables or housing with discrete adjustment   | Fella (2014)                                                                                            |                                                 |

### Firm dynamics

| Class     | Papers                                          |
| --------- | ----------------------------------------------- |
| Hopenhayn | Hopenhayn (1992); Hopenhayn and Rogerson (1993) |

### Incomplete-markets general equilibrium

| Class            | Papers                                                                                                          |
| ---------------- | --------------------------------------------------------------------------------------------------------------- |
| Aiyagari–Huggett | Huggett (1993); Aiyagari (1994); Huggett (1997)                                                                 |
| Krusell–Smith    | Krusell and Smith (1998); Den Haan, Judd and Juillard (2010); Auclert et al. (2021), Appendix B.1; Cao (2020)   |
| HANK             | Kaplan, Moll and Violante (2018); Auclert et al. (2021), Appendix B.2 (one asset) and Appendix B.3 (two assets) |
| Life-cycle HANK  | Bardóczy, Savoia and Velásquez-Giraldo (2025)                                                                   |

### Representative agent (complete markets)

| Class | Papers |
|---|---|
| Real business cycle | To be assigned |
| Standard New Keynesian | To be assigned |
| Brock–Mirman growth | Brock and Mirman (1972) |

### Agent-based macroeconomics

| Class | Papers |
|---|---|
| Agent-based macro model | To be assigned |

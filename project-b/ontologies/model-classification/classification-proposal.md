## Model classification

This note proposes a classification of dynamic economic models for the working group's
[Community Library](https://quantecon.github.io/community-library/) of baseline models in Project B.

The classification has three levels and draws primarily on how economists group models in the literature.

| Level           | Definition                                                                                                          | Example                                                                              |
| --------------- | ------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Study area      | General area of study, characterised by an important economic feature that characterizes a field of study           | Incomplete-market general equilibrium                                                |
| Model class     | Group of model characterised by a collection of papers on one economic environment.                                 | Aiyagari–Huggett, Krusell–Smith, Consumption-Saving.                                 |
| Individual spec | Particular instantiation of a model with a theoretical structure structure. Possibly drawn from a particular paper. | Krusell–Smith model following Auclert et al. (2021); Aiyagari as in Aiyagari (1994). |

Each numerical solution in the library corresponds to one individual spec. The same spec can be
solved under different calibrations and numerical assumptions. Toolkits are compared on a common spec.

- A paper may be assigned to more than one class. In the supplement to Auclert et al. (2021),
  Appendix B.1 specifies a Krusell–Smith model and Appendices B.2 and B.3 specify
  heterogeneous-agent New Keynesian (HANK) models.
- A model class may contain several individual specs, and a spec may draw on more than one paper. For example, Krusell and Smith (1998) and Auclert et al. (2021) use different processes for
  idiosyncratic shocks in their Krusell–Smith models. Each model defines a separate spec for
  comparing numerical solutions.

## Areas, classes and papers

Full citations are in [references.md](references.md).

### Consumption–saving (no equilibrium)

| Class                                          | Papers                                                                                                  | Individual spec |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------- | --------------- |
| Income fluctuation problem                     | Schechtman and Escudero (1977); Deaton (1991); Li and Stachurski (2014); Ma, Stachurski and Toda (2020) | TBC             |
| Buffer-stock saving                            | Carroll (1992, 1997); Carroll and Shanker, *Theoretical Foundations of Buffer Stock Saving*             | <ul><li>*Theoretical Foundations of Buffer Stock Saving*</li></ul> |
| Retirement choice                              | Iskhakov, Jørgensen, Rust and Schjerning (2017)                                                         | <ul><li>Consumption and retirement timing in Iskhakov et al. (2017)</li></ul> |
| Durables or housing with continuous adjustment | Druedahl (2021)                                                                                         | TBC             |
| Durables or housing with discrete adjustment   | Fella (2014)                                                                                            | <ul><li>Consumption and discrete housing adjustment in Fella (2014)</li></ul> |

### Firm dynamics

| Class     | Papers                                          | Individual spec |
| --------- | ----------------------------------------------- | --------------- |
| Hopenhayn | Hopenhayn (1992); Hopenhayn and Rogerson (1993) | TBC |

### Incomplete-markets general equilibrium

| Class            | Papers                                                                                                          | Individual spec |
| ---------------- | --------------------------------------------------------------------------------------------------------------- | --------------- |
| Aiyagari–Huggett | Huggett (1993); Aiyagari (1994); Huggett (1997)                                                                 | <ul><li>Production economy without aggregate risk in Aiyagari (1994)</li></ul> |
| Krusell–Smith    | Krusell and Smith (1998); Den Haan, Judd and Juillard (2010); Auclert et al. (2021), Appendix B.1; Cao (2020)   | <ul><li>Original model in Krusell and Smith (1998)</li><li>Krusell–Smith model in Auclert et al. (2021), Supplemental Appendix B.1</li></ul> |
| HANK             | Kaplan, Moll and Violante (2018); Auclert et al. (2021), Appendix B.2 (one asset) and Appendix B.3 (two assets) | <ul><li>One-asset HANK (Auclert et al., 2021, Appendix B.2)</li><li>Two-asset HANK in discrete time (Auclert et al., 2021, Appendix B.3)</li><li>Two-asset HANK in continuous time (Kaplan, Moll and Violante, 2018)</li></ul> |
| Life-cycle HANK  | Bardóczy, Savoia and Velásquez-Giraldo (2025)                                                                   | TBC |

### Representative agent (complete markets)

| Class | Papers | Individual spec |
|---|---|---|
| Real business cycle | To be assigned | TBC |
| Standard New Keynesian | To be assigned | TBC |
| Brock–Mirman growth | Brock and Mirman (1972) | TBC |

### Agent-based macroeconomics

| Class | Papers | Individual spec |
|---|---|---|
| Agent-based macro model | To be assigned | TBC |

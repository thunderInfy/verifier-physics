## EXPLORATORY: extraction agreement, repository-weighted row and cause buckets (not the headline)

| row | entry P vs Q agreement |
|---|---|
| pooled (the headline definition, unchanged) | 0.9435 |
| EXPLORATORY: each repository weighted equally | 0.7450 |
| EXPLORATORY: pooled with jacobwilliams__Fortran-Astrodynamics-Toolkit excluded (it holds 74.0% of the positions) | 0.8217 |


Repositories with no position (left out of the weighted row): cselab__aphros, flexi-framework__flexi, mdolab__adflow, stfc__PSyclone, usnistgov__fipy.

### Per repository

| repository | positions | P vs Q agree | rate |
|---|---|---|---|
| CliMA__ClimaTimeSteppers.jl | 38 | 19 | 0.5000 |
| GeoscienceAustralia__anuga_core | 43 | 30 | 0.6977 |
| SciML__RootedTrees.jl | 142 | 142 | 1.0000 |
| code-saturne__code_saturne | 26 | 26 | 1.0000 |
| conservation-laws__ryujin | 119 | 115 | 0.9664 |
| cselab__aphros | 0 | 0 | n/a |
| flexi-framework__flexi | 0 | 0 | n/a |
| gimli-org__pyGIMLi | 21 | 9 | 0.4286 |
| idaholab__moose | 85 | 74 | 0.8706 |
| jacobwilliams__Fortran-Astrodynamics-Toolkit | 1468 | 1448 | 0.9864 |
| mberto79__XCALibre.jl | 33 | 0 | 0.0000 |
| mdolab__adflow | 0 | 0 | n/a |
| stfc__PSyclone | 0 | 0 | n/a |
| trixi-framework__Trixi.jl | 9 | 9 | 1.0000 |
| usnistgov__fipy | 0 | 0 | n/a |

### Disagreement causes (bucket from the adjudicator's `ambiguous` flag)

| repository | bucket | what | positions |
|---|---|---|---|
| CliMA__ClimaTimeSteppers.jl | extractor deviated from a clear brief rule | P vs Q: disagree | 19 |
| CliMA__ClimaTimeSteppers.jl | extractor deviated from a clear brief rule | Q vs adjudicated: wrong | 19 |
| GeoscienceAustralia__anuga_core | brief ambiguity (our wording) | P vs Q: disagree | 13 |
| GeoscienceAustralia__anuga_core | brief ambiguity (our wording) | P vs adjudicated: wrong | 13 |
| conservation-laws__ryujin | extractor deviated from a clear brief rule | P vs Q: disagree | 4 |
| conservation-laws__ryujin | extractor deviated from a clear brief rule | Q vs adjudicated: wrong | 4 |
| gimli-org__pyGIMLi | extractor deviated from a clear brief rule | P vs Q: disagree | 12 |
| gimli-org__pyGIMLi | extractor deviated from a clear brief rule | P vs adjudicated: wrong | 10 |
| gimli-org__pyGIMLi | extractor deviated from a clear brief rule | Q vs adjudicated: wrong | 2 |
| idaholab__moose | brief ambiguity (our wording) | P vs Q: disagree | 8 |
| idaholab__moose | brief ambiguity (our wording) | P vs adjudicated: wrong | 8 |
| idaholab__moose | extractor deviated from a clear brief rule | P vs Q: disagree | 3 |
| idaholab__moose | extractor deviated from a clear brief rule | Q vs adjudicated: wrong | 3 |
| jacobwilliams__Fortran-Astrodynamics-Toolkit | brief ambiguity (our wording) | P vs Q: disagree | 8 |
| jacobwilliams__Fortran-Astrodynamics-Toolkit | brief ambiguity (our wording) | P vs adjudicated: wrong | 6 |
| jacobwilliams__Fortran-Astrodynamics-Toolkit | brief ambiguity (our wording) | Q vs adjudicated: wrong | 8 |
| jacobwilliams__Fortran-Astrodynamics-Toolkit | extractor deviated from a clear brief rule | P vs Q: disagree | 12 |
| jacobwilliams__Fortran-Astrodynamics-Toolkit | extractor deviated from a clear brief rule | P vs adjudicated: wrong | 11 |
| jacobwilliams__Fortran-Astrodynamics-Toolkit | extractor deviated from a clear brief rule | Q vs adjudicated: wrong | 11 |
| mberto79__XCALibre.jl | brief ambiguity (our wording) | P vs Q: disagree | 9 |
| mberto79__XCALibre.jl | brief ambiguity (our wording) | P vs adjudicated: wrong | 3 |
| mberto79__XCALibre.jl | brief ambiguity (our wording) | Q vs adjudicated: wrong | 9 |
| mberto79__XCALibre.jl | extractor deviated from a clear brief rule | P vs Q: disagree | 24 |
| mberto79__XCALibre.jl | extractor deviated from a clear brief rule | P vs adjudicated: wrong | 24 |

### Invented off-schema fields (distinct, per record)

| repository | P | Q | adjudicated |
|---|---|---|---|
| CliMA__ClimaTimeSteppers.jl | 0 | 0 | 1 |
| GeoscienceAustralia__anuga_core | 26 | 12 | 12 |
| SciML__RootedTrees.jl | 0 | 0 | 0 |
| code-saturne__code_saturne | 0 | 0 | 0 |
| conservation-laws__ryujin | 4 | 4 | 4 |
| cselab__aphros | 0 | 0 | 0 |
| flexi-framework__flexi | 0 | 0 | 0 |
| gimli-org__pyGIMLi | 14 | 0 | 0 |
| idaholab__moose | 0 | 0 | 98 |
| jacobwilliams__Fortran-Astrodynamics-Toolkit | 53 | 69 | 82 |
| mberto79__XCALibre.jl | 0 | 0 | 0 |
| mdolab__adflow | 0 | 0 | 0 |
| stfc__PSyclone | 0 | 0 | 0 |
| trixi-framework__Trixi.jl | 0 | 0 | 0 |
| usnistgov__fipy | 0 | 0 | 0 |

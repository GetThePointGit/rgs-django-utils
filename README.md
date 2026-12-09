# rgs-django-utils

Twee Django-pakketten in één repo. Ze houden elk hun eigen naam, versie,
changelog en tests.

| Pakket               | Map                                                         | Wat                                                                       |
| -------------------- | ----------------------------------------------------------- | ------------------------------------------------------------------------- |
| `rgs-django-utils`   | [`packages/rgs-django-utils/`](packages/rgs-django-utils)   | Datamodel-hulpmiddelen, Hasura-metadata, JSON-schema, autorisatie, upsert |
| `rgs-django-spatial` | [`packages/rgs-django-spatial/`](packages/rgs-django-spatial) | Datamodel en routes voor configureerbare kaarten; bouwt op utils          |

## Installeren in een consumer

Elk pakket wordt gepind op zijn eigen tag, met `subdirectory`:

```toml
# <app>/backend/pixi.toml
[feature.prod.pypi-dependencies]
rgs-django-utils = { git = "https://github.com/GetThePointGit/rgs-django-utils.git", tag = "rgs-django-utils@0.20.0", subdirectory = "packages/rgs-django-utils" }
rgs-django-spatial = { git = "https://github.com/GetThePointGit/rgs-django-utils.git", tag = "rgs-django-spatial@0.15.0", subdirectory = "packages/rgs-django-spatial" }

# Ontwikkelen tegen een checkout naast de app:
[feature.dev.pypi-dependencies]
rgs-django-utils = { path = "../../rgs-django-utils/packages/rgs-django-utils", editable = true }
rgs-django-spatial = { path = "../../rgs-django-utils/packages/rgs-django-spatial", editable = true }
```

Oudere versies: `rgs-django-utils` tot en met `v0.19.0` staat in deze repo in
de root (tag `vX.Y.Z`, zonder `subdirectory`); `rgs-django-spatial` tot en met
`v0.14.0` staat in de oude repo `rgs-django-spatial`.

## Ontwikkelen

Eén pixi-workspace in de root, met beide pakketten als editable path-dep:

```bash
pixi install
pixi run tests-utils      # heeft PostGIS op poort 5431 nodig
pixi run tests-spatial    # sqlite
pixi run quality          # pre-commit over de hele repo, gelijk aan CI
```

De uitleg per pakket staat in de README van dat pakket.

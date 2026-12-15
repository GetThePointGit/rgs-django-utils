# Changelog

All notable changes to rgs-django-utils will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.23.0] - 2026-12-15

### Changed
- **`init_sentry(celery=True)` maakt geen cron-monitors in Sentry meer aan.**
  `monitor_beat_tasks` staat alleen nog aan met de nieuwe parameter
  `sentry_crons=True` (en nog steeds nooit in `preview`). Sentry rekent per
  monitor af. **Actie voor een consumer die de monitors wil houden:**
  `sentry_crons=True` meegeven. Wie overstapt naar Uptime Kuma verwijdert de
  bestaande monitors daarna met de hand in Sentry; ze komen niet meer terug.

### Added
- **Push per Celery-taak naar Uptime Kuma** (`observability.connect_kuma_push`).
  Neemt een mapping `{taaknaam: push-URL}` aan (taaknaam = `task.name`) en
  hangt handlers aan `task_success` en `task_failure`: na een geslaagde run
  `status=up&msg=OK`, na een fout `status=down&msg=<exceptieklasse>`. Eén
  poging, timeout 5 s; een mislukte push logt een waarschuwing zonder de URL en
  laat de taak nooit falen. Een lege mapping of een taak die er niet in staat
  betekent geen push. Losse bouwstenen: `kuma_push` en
  `make_kuma_push_handlers`.
- **Redactie van meerdere push-URL's.** `redact_kuma_url` (en dus
  `before_send_redacted` en `before_breadcrumb`) maskeert naast
  `KUMA_HEARTBEAT_URL` ook elke URL uit de setting `KUMA_PUSH_URLS`. De app zet
  daar dezelfde mapping in die naar `connect_kuma_push` gaat.

## [0.22.0] - 2026-12-13

### Added
- **Infrastructuurruis uit Sentry** (`rgs_django_utils.sentry_infra`).
  `before_send` (en dus `init_sentry`) haalt elk event eerst door
  `filter_infra_ruis`:
  - meldingen van de herverbind-lussen van celery (`consumer: Cannot connect
    to …`), beat (`beat: Connection error …`) en flower (`Failed to capture
    events …`) vallen weg;
  - verbindingsfouten naar de database (psycopg/Django) en de broker
    (kombu/amqp/celery) krijgen de fingerprint `["infra-verbinding", <soort>]`,
    de tag `infra_verbinding` en het niveau `warning`. Ze landen daardoor in
    één issue per soort in plaats van één per pod, taak en health-probe.

  Een consumer hoeft niets te doen. Het bestand heeft geen imports buiten de
  standaardbibliotheek, zodat een app zonder deze lib het kan overnemen.

## [0.21.0] - 2026-12-11

### Added
- **sentry-sdk 3 ondersteund, naast versie 2.** Het bereik gaat van `>=2.0,<3`
  naar `>=2.0,<4`; `observability` kiest per major de juiste aanroep
  (`sentry_major()`). Een consumer hoeft niets te doen: zijn eigen lock bepaalt
  welke versie hij krijgt, en met versie 2 verandert er niets. Wat er onder
  versie 3 anders loopt:
  - `init_sentry` geeft `data_collection` mee in plaats van
    `send_default_pii=False` en `profiles_sample_rate=0.0`; die twee opties
    bestaan niet meer en geven een `TypeError`. `SENTRY3_DATA_COLLECTION` zet
    gebruikersgegevens, cookies, request-bodies en query-parameters van de
    database uit, het equivalent van `send_default_pii=False`. Versie 3
    verzamelt die standaard juist wel.
  - `sentry_task_middleware` opent een segment-span met `start_span` in plaats
    van `start_transaction` (verwijderd in versie 3). De traces_sampler herkent
    de taak nog steeds aan `TASK_OP` en de taaknaam.
  - **Gedragsverschil:** de gebruiker die de app zelf met `set_user` zet, staat
    onder versie 3 nog wel op foutmeldingen, maar niet meer op spans (traces).
    Dat hangt aan dezelfde schakelaar (`user_info`) als het automatisch
    verzamelen van gebruikersgegevens, dat uit moet blijven.
- Getest in de tox-omgeving `py3.14-django5.2-sentry3` (ook in CI op een pull
  request), met twee tests tegen de echte SDK: de init-opties worden
  geaccepteerd, en de sampler ziet `op` en naam van een Procrastinate-taak. De
  pixi-omgeving van deze repo blijft op versie 2.

## [0.20.1] - 2026-12-11

### Changed
- **SQLAlchemy 2.1 en GeoAlchemy2 0.21 toegestaan en getest.** De bereiken gaan
  van `~=2.0.0` naar `>=2.0,<2.2` en van `~=0.20.0` naar `>=0.20,<0.22`; de
  pixi-omgeving van deze repo test nu met SQLAlchemy 2.1.10 en GeoAlchemy2
  0.21.0. De code is niet gewijzigd. Een consumer hoeft niets te doen: zijn
  eigen lock bepaalt welke versie hij krijgt.
- **Python 3.14 getest** (waterworks#968). Python 3.14 staat in de tox-envlist
  en in de CI-matrix: pull requests testen 3.12 en 3.14 met Django 5.2 (de
  versies waarop de consumers draaien), `main`, het weekschema en handmatige
  runs ook 3.13. De code is niet gewijzigd; op 3.14 draait het pakket met
  numpy 2 en pandas 2.3, omdat numpy 1.26 en pandas 2.2 daar geen build voor
  hebben.

## [0.20.0] - 2026-12-08

### Changed
- **Het pakket staat in `packages/rgs-django-utils/`** (#81). De repo bevat nu
  ook `rgs-django-spatial`; de code van dit pakket is niet gewijzigd.
  **Wat de consumer doet:** de git-pin krijgt
  `subdirectory = "packages/rgs-django-utils"` en de tag heet voortaan
  `rgs-django-utils@x.y.z` (was `vx.y.z`); een editable path-dep wijst naar
  `…/rgs-django-utils/packages/rgs-django-utils`. Pins op `v0.19.0` en ouder
  blijven werken zonder `subdirectory`.

## [0.19.1] - 2026-11-21

### Changed
- **Django 6.1 toegestaan en getest** (waterworks#661). De bovengrens gaat
  van `<6.1` naar `<6.2`, en Django 6.1 staat in de tox-envlist en in de
  matrix voor `main`, het weekschema en handmatige runs. Pull requests testen
  nog steeds alleen de productieversie, 5.2.

## [0.19.0] - 2026-11-20

### Changed
- **Nederlandse veldnamen** (waterworks#320). De `verbose_name`s die nog
  Engels waren of ontbraken zijn vertaald: `name` op `BaseEnum` heet nu
  "naam", `db_last_modified` op `ModificationMixin` "laatst aangepast in
  centrale database", en in de beschrijvingstabellen "volgorde",
  "omschrijving", "naam", "dbf-naam", "mag leeg zijn", "importmodus" en
  "standaardwaarde of functie". De rollen `dev_man` en `dev` heten
  "Ontwikkelaar (beheer)" en "Ontwikkelaar".
- **Let op voor afnemers.** `BaseEnum.name` en
  `ModificationMixin.db_last_modified` zijn abstracte velden: na de bump
  geeft `makemigrations` in de app een `AlterField` per enum-tabel en per
  tabel met de mixin (alleen `verbose_name`, geen SQL). Migratie
  `0004_nederlandse_veldnamen` dekt de eigen tabellen van de lib, inclusief
  `EnumAccessThrough`.

## [0.18.0] - 2026-11-19

### Added
- **`HasuraConfig.register_relationship`** (waterworks#548). Registreert een
  handmatige Hasura-relatie (`manual_configuration`) tussen twee tabellen die
  in de database geen foreign key hebben, bv. een scope-kolom `access_id` die
  naar een project wijst. De generator zet hem op de tabel, zodat een
  rechtenfilter erlangs kan. Een relatie naar een tabel die niet in de
  metadata staat, of met een naam die al bestaat, laat de generatie falen met
  een `ValueError` in plaats van stil weg te vallen.

## [0.17.0] - 2026-11-18

### Added
- **`rgs_django_utils.observability`** (#64, waterworks#757). De
  observability-basis die waterworks en urbanworks elk als
  `thissite/observability.py` hadden, staat nu één keer in de lib:
  `parse_log_levels`, `build_logging_config`, `PrometheusLogCounterHandler`
  (teller `wit_log_records_total`), `make_traces_sampler`, `before_send`,
  `is_interactive_shell` en `init_sentry`. App-specifieke keuzes zijn
  parameters van `init_sentry`: de sample rates, `celery=True` (Sentry's
  `CeleryIntegration`, zonder beat-monitors in `preview`), `redact_kuma=True`
  (Kuma push-URL uit events en breadcrumbs, setting `KUMA_HEARTBEAT_URL`),
  `health_paths` en `unsampled_tasks`. De sampler herkent zowel Celery-taken
  (`celery_job`) als Procrastinate-taken (transactie-`op` `TASK_OP`).
  `sentry_task_middleware` (Procrastinate) en `silence_http_loggers` zijn
  losse functies die de app zelf ophangt; er wordt niets automatisch
  geregistreerd.
- **`rgs_django_utils.media_storage`** (#64). `default_media_storage`,
  `media_nested_storage` en `tiles_storage_entry` bouwen de `STORAGES`-entries
  voor media en tiles (lokaal of S3 via `django-fsspec`). De harde validatie
  van bucket/key/secret staat standaard aan; `validate=False` slaat hem over en
  `env_names` bepaalt welke variabelenamen de foutmelding noemt.
- **Extra `rgs-django-utils[observability]`**: `sentry-sdk` en
  `prometheus-client`. De rest van de lib heeft ze niet nodig; alleen
  `rgs_django_utils.observability` importeert ze (`sentry-sdk` pas bij een
  echte `init_sentry` of in de taak-middleware).

### Notes voor afnemers
- De handlerklasse in de logging-config heet nu
  `rgs_django_utils.observability.PrometheusLogCounterHandler`. Vervang de
  eigen `thissite/observability.py` en `thissite/media_storage.py` door imports
  uit de lib; voor gelijk gedrag roept waterworks `init_sentry(..., celery=True)`
  aan en urbanworks `init_sentry(..., redact_kuma=True,
  unsampled_tasks={...})` plus `validate=False` op de storage-functies.
- De standaard-`HEALTH_PATHS` is de vereniging van beide apps
  (`/livez/`, `/readyz/`, `/health/`, `/metrics`).

## [0.16.2] - 2026-11-12

### Fixed
- **JSON-schema-export: nullable `ArrayField` krijgt `type: ["array", "null"]`.**
  `null=True` werd voor arrayvelden genegeerd (altijd `"array"`), terwijl
  andere velden wel nullable werden. Daardoor kon de UI NULL ("geen waarde")
  niet onderscheiden van een lege lijst (waterworks ww#846/#848: leggerpunten).
  Let op voor afnemers: wie `type === "array"` letterlijk vergelijkt, moet ook
  `["array", "null"]` herkennen.

## [0.16.1] - 2026-11-06

### Changed
- **Gedeelde dev-config uit `GetThePointGit/rgs-dev-config`** (rgs-ui-stack#305,
  #65). De ruff-kernregels staan in `ruff-gedeeld.toml` (kopie, `pyproject.toml`
  extendt hem); lokaal blijven alleen `extend-exclude` en de repo-eigen
  per-file-ignores. Gevolgen: `D401` wordt genegeerd (Nederlandse docstrings),
  `fixable = ["I"]` (ruff repareert automatisch alleen nog imports) en
  `F403` erbij voor `__init__.py`. Verder `.editorconfig`, Dependabot voor
  GitHub Actions, de herbruikbare workflow `dev-config-check.yml` in CI, de
  python-pin `3.12.*` en ruff gepind op 0.16.3 (pixi én pre-commit).

## [0.16.0] - 2026-10-20

### Added
- **`write_models_to_json_schema --check`** (waterworks#494). Schrijft niets,
  vergelijkt het bestand op `--path` met een verse generatie en faalt (exit 1)
  met een korte samenvatting van de verschillen: nieuwe/vervallen tabellen,
  per gewijzigde tabel de velden erbij/weg/gewijzigd en tabelmetadata, of
  "alleen opmaak of volgorde". Exit 0 als het bestand byte-identiek is. De
  exporter is daarvoor gesplitst in `build_datamodel_json_schema()`,
  `render_datamodel_json_schema()`, `export_datamodel_to_json_schema()` en
  `check_datamodel_json_schema()`; `summarize_schema_differences()` is de pure
  vergelijking. De uitvoer van het schrijven is ongewijzigd (byte-identiek).

### Changed
- **CI: de `djangomain`-omgevingen testen nu echt tegen Django main** (utils#53).
  De package-metadata pint `Django<6.1`, waardoor tox's `install_package_deps`
  de main-tarball uit `deps` stilletjes door de nieuwste release verving (de
  jobs draaiden Django 6.0). Django main wordt nu ná het pakket geïnstalleerd
  (`commands_pre`, `--no-deps`) en de omgeving print de versie. De main-jobs
  draaien alleen op `main`/weekly/handmatig en zijn `continue-on-error`.
  Geen wijziging in de code of de PR-CI (`py3.12-django5.2`).

### Fixed
- **`HasuraTrackedView.all()` heeft een vaste volgorde.** Het gaf een set
  terug, waarvan de iteratievolgorde per proces verschilt (klasse-hash op
  geheugenadres). Daardoor wisselden de views van plaats in de
  JSON-schema-export, de Hasura-metadata en de view-installatie, en gaf elke
  `generate_hasura_metadata` of `write_models_to_json_schema` volgorde-ruis.
  Nu een lijst, ontdubbeld en gesorteerd op `__module__` + `__qualname__`.
  Twee runs in losse processen zijn byte-identiek. Bij de eerstvolgende
  generatie in een afnemer ontstaat eenmalig een volgorde-diff (utils#59).
- **Getrackte `.pixi`-symlink verwijderd.** Een zelfverwijzende symlink
  `.pixi -> ../rgs-django-utils/.pixi` was per ongeluk meegecommit (#62);
  in een worktree én in de hoofdcheckout gaf dat "Too many levels of symbolic
  links" bij elk `pixi`-commando. Lokaal herstellen: `rm .pixi && pixi install`.

## [0.15.1] - 2026-10-06

### Changed
- **JSON-schema-export opgeschoond, zonder wijziging in de uitvoer.** Lange
  functies in `export_datamodel_to_json_schema` zijn opgesplitst in helpers en
  dode meta-model-vergelijkingen plus `_metadata_def` zijn verwijderd. Het
  gegenereerde schema is byte-identiek aan dat van 0.15.0 (utils#57).

## [0.15.0] - 2026-10-02

### Security
- **Update-permissies krijgen een post-update-check gelijk aan de filter.**
  De Hasura-generator zette bij alle update-permissies `check: {}`. Daardoor
  mocht een rij naar een staat buiten de eigen scope worden geüpdatet: een
  `proj_man` van project A kon een `auth_user_project`-rij naar project B
  verplaatsen en zo rechten op B krijgen. De `check` is nu gelijk aan de
  `filter` ("zelfde scope vóór en ná de update"). Dit is een gedragswijziging:
  regenereer de metadata in de consumers (rgs-django-utils#25).

### Added
- **`TPerm`: `update_check` naast `update`.** Een rol die een andere
  post-update-check nodig heeft, declareert die als
  `{"update": <filter>, "update_check": <check>}`; `{}` zet de check expliciet
  uit. Een `update_check` zonder `update` geeft een `ValueError`.

### Changed
- **Django 5.1 (EOL december 2025) uit de testmatrix** van `tox.ini` en de
  CI-workflow, en de classifier `Framework :: Django :: 5.1` vervalt. De
  dependency-range (`Django>=5.0,<6.1`) blijft ongewijzigd (utils#51).

## [0.14.1] - 2026-09-29

### Fixed
- **`generate_hasura_metadata --apply` herlaadt Hasura na de apply.** Na een
  geslaagde `replace_metadata` volgt `reload_metadata` met `reload_sources: true`.
  `replace_metadata` alleen ververst de enum-cache van Hasura niet, waardoor een
  nieuwe enum-rij (bv. module `O` in waterworks) in GraphQL onbekend bleef tot
  iemand met de hand herlaadde. Een mislukte of inconsistente reload laat het
  commando falen, net als de apply zelf (waterworks#615).

## [0.14.0] - 2026-09-29

### Added
- **`TableDescription.display_field`: het weergaveveld van een model.** Eén veld
  (bv. `"ids"` of `"name"`) dat een record leesbaar benoemt, voor plekken waar een
  UI één record moet tonen, zoals een keuzelijst. Een pad met punten
  (`"profile_location.ids"`) volgt forward `ForeignKey`/`OneToOneField`-relaties.
  `TableDescriptionGetter.display_field` valideert het pad (`ImproperlyConfigured`
  bij een onbekend veld of een pad dat op een relatie eindigt);
  `resolve_display_field()` geeft het eindveld terug.
- JSON-schema-export: `x-displayField` op het root-schema en op elke `$defs`-objectdefinitie
  van een model met een weergaveveld.

## [0.13.1] - 2026-09-28

### Fixed
- **JSON-schema-export: de relatie naar een extended enum is nu `readOnly`.**
  Een FK naar een extended enum levert `<veld>_id` (de keuze) en `<veld>` als
  `$ref` naar het enum-record. Dat record is referentiedata; zonder `readOnly`
  stuurde de formulierbouwer in waterworks-ui het als geneste insert mee, wat
  Hasura weigert (`field 'classification' not found in type:
  'ss_classification_insert_input'`). `<veld>_id` blijft schrijfbaar.

## [0.13.0] - 2026-09-25

### Added
- `build_claim_function_sql(..., aliases=)` en `settings.CLAIM_ROLE_ALIASES`: een
  id buiten `PERMISSION_TREE` (bv. de stafrol-id `sys_admin` van
  `@getthepointgit/auth`) levert de claimketen van een boomrol (`sys_adm`).

## [0.12.3] - 2026-09-23

### Fixed
- **`get_modules_string` gaf voor elke invoer behalve `"*"` een masker met
  alleen punten.** De functie liep over `settings.AVAILABLE_MODULES` — een
  lijst van dicts — en vergeleek die dicts met losse module-letters, wat nooit
  waar is. Daardoor kreeg elke tabel of veld met een expliciete
  `modules=`-configuratie een leeg masker (`".........."`) in de
  `description_*`-tabellen in plaats van zijn eigen modules. De functie loopt
  nu over de module-letters zelf, accepteert naast `"*"` en één letter ook
  meerdere letters (`"DP"`) of een iterable van letters/enum-constanten, en
  noemt in de `ValueError` welke letter onbekend is. `AVAILABLE_MODULES` wordt
  per aanroep uit de settings gelezen in plaats van bij import, zodat
  `override_settings` werkt.
  **Consumer-actie:** draai `manage.py sync_db_description` opnieuw, zodat de
  `description_*`-tabellen de juiste maskers krijgen.

## [0.12.2] - 2026-09-21

### Fixed
- **`ModificationMetaMixin.db_last_modified` is leesbaar voor `project_read`
  in plaats van `proj_read`.** De acht andere auditvelden van de mixin staan
  al op de ouderrol `project_read` (via `audit_perm()`); alleen dit veld stond
  op de bladrol `proj_read`, waardoor het leesrecht in de praktijk bij niemand
  landde (waterworks#445). Het veld blijft select-only — geen rol krijgt er
  insert of update op, want de server zet het via `auto_now`.
  **Consumer-actie:** genereer de Hasura-metadata opnieuw
  (`manage.py generate_hasura_metadata`); op elke tabel met deze mixin krijgt
  `db_last_modified` dezelfde select-rollen als `last_modified_at`.

## [0.12.1] - 2026-09-21

### Fixed
- **`install_db_defaults_and_relation_cascading` behoudt nu de bestaande
  deferrability van een FK-constraint.** De functie herschreef elke FK met
  `on_delete` CASCADE/SET_NULL/SET_DEFAULT altijd als
  `DEFERRABLE INITIALLY IMMEDIATE`, ongeacht de bestaande staat. Een migratie
  die bewust `DEFERRABLE INITIALLY DEFERRED` zet (zodat een sync-batch ouder-
  en kindrij in willekeurige volgorde binnen één transactie kan inserten)
  overleefde daardoor noch `manage.py migrate` (via de `post_migrate`-hook)
  noch `migrate_and_update`: de eerstvolgende migratie zette de constraint
  stilzwijgend terug naar `INITIALLY IMMEDIATE`. De constraint blijft altijd
  deferrable; alleen de `INITIALLY DEFERRED`/`INITIALLY IMMEDIATE`-status
  volgt nu de bestaande constraint (`pg_constraint.condeferred`).

## [0.12.0] - 2026-09-20

### Added
- **`Config(enum_filter=...)`** beperkt het `oneOf` dat de JSON-schema-generator
  voor een FK-veld naar een enum-tabel maakt tot de rijen die aan alle
  sleutel/waarde-paren voldoen, bv. `{"kind": "soil_type"}`. Nodig voor een
  enum-tabel die meerdere soorten in één tabel bewaart (bv. `enum_boring_code`
  in waterworks): zonder filter kreeg elk veld dat naar zo'n tabel verwijst
  alle rijen van alle soorten in zijn `oneOf`. Sleutels matchen tegen de
  kolomnamen in `default_records()`, met of zonder `_id`-staart.
- **`standards` per enum-optie.** Heeft de enum-tabel een `standards`-kolom in
  `default_records()`, dan draagt elke optie in het `oneOf` zijn normvarianten
  mee als `{"const", "title", "standards": [...]}`.
- `SchemaGenerator._enum_def(self, model_class, *, field=None)` geeft het veld
  door zodat `enum_filter` uit `Config` gelezen kan worden; de twee
  call-sites die een specifiek veld schema genereren geven nu `field=field`
  mee. De aanroepen die de enum-tabel zelf als los `$defs`-object opnemen
  (in `_ensure_def` en de app-lus) blijven zonder `field` en tonen dus het
  volledige `oneOf`.

## [0.11.0] - 2026-09-18

### Removed
- **De library registreert de waterworks-objecten `vw_auth_uman_roles_summary_type`
  (view) en `auth_uman_get_roles_summary` (functie) niet meer in de
  Hasura-metadata** (#37). Ze stonden hardgecodeerd in
  `commands/hasura_permissions.py` en kwamen daardoor in de metadata van élk
  project. Een project zonder die objecten (urbanworks) kreeg twee permanente
  inconsistenties, en sinds 0.10.0 faalt `--apply` daarop. Waterworks gebruikt
  ze ook niet meer. Waterworks moet na deze versie de view en functie zelf
  droppen (`postgres/install/99_last/auth_roles_summary.sql`) en de metadata
  opnieuw genereren.

  Versie 0.11.0: minor, want de metadata van waterworks verandert hierdoor.

## [0.10.0] - 2026-09-18

### Changed
- **`generate_hasura_metadata --apply` faalt nu hard als de metadata niet is
  toegepast.** Vijf paden eindigden met exit 0 zonder iets toe te passen: een
  ontbrekend metadatabestand (`--apply-only`), een ontbrekende
  `HASURA_GRAPHQL_URL`, een ontbrekend `HASURA_GRAPHQL_ADMIN_SECRET`, een
  `HTTPError` en een `URLError`. In een deploy-job onder `set -e` betekende dat:
  job `Complete`, groen dashboard, en de rechten in Hasura ongewijzigd. Alle
  vijf geven nu een `CommandError`
  (`management/commands/generate_hasura_metadata.py`).
- De succesmelding `Successfully ran generate_hasura_metadata` stond *boven* de
  apply en staat nu erna. Het log eindigde daardoor altijd op "succes",
  ongeacht wat de apply deed.
- Een inconsistente apply is standaard een fout. Hasura neemt de metadata aan
  (`allow_inconsistent_metadata`) maar laat de objecten vallen die het niet kon
  plaatsen -- precies de plek waar permissies ongemerkt verdwijnen. Dat gaf
  eerder alleen een waarschuwing.

### Added
- `--allow-inconsistent` op `generate_hasura_metadata`: laat een inconsistente
  apply bewust door als waarschuwing in plaats van als fout.

### Fixed
- De URL en het admin-secret worden weer uit de omgeving gelezen als de
  Django-settings ze niet hebben. De bestaande `if settings is None`-tak liep
  nooit (`settings` is een `LazySettings` en is nooit `None`), waardoor een
  ontbrekende instelling een kale `AttributeError` gaf in plaats van een
  bruikbare melding.

### Upgrade
Deploys worden hiermee strenger. Een omgeving waar de apply vandaag stil
mislukt, krijgt nu een rode job -- dat is de bedoeling, maar reken erop bij de
eerste uitrol. Wie bewust wil doorgaan bij inconsistenties zet
`--allow-inconsistent` in de job. De aanroep zonder `--apply` verandert niet.

## [0.9.1] - 2026-09-18

### Fixed
- **Beveiliging.** `JwtUserToken.authenticate` toetste `claims.is_authenticated`
  zonder haakjes, terwijl dat een methode is. Een gebonden methode is altijd
  waar, dus de controle was een no-op: elk bearer-token kwam door de
  authenticatielaag heen -- ook een token waarvan `decode_jwt` de handtekening
  al had afgekeurd (die geeft bij een ongeldige handtekening bewust `None`
  terug in plaats van te raisen). Consumenten die hun autorisatie op `user_id`
  of een rolcheck bouwen vielen bij toeval alsnog dicht, maar een endpoint dat
  alleen "is er iemand ingelogd" nodig heeft had geen slot.
  `JwtModuleToken` was niet geraakt: die roept `has_allowed_role()` wel aan
  (`utils/authorization.py`).
- `Claims.is_authenticated()` geeft een echte `bool` terug in plaats van de
  user of de rollenlijst, en `Claims.__getitem__` roept de methode aan voor die
  ene sleutel -- `{**claims}` gaf eerder de gebonden methode door, dus een
  template die daarop gate't liet iedereen door (`permissions/claims.py`).

### Upgrade
Geen actie nodig naast de versiebump. Tokens die eerder ten onrechte werden
geaccepteerd, worden nu geweigerd; dat is de fix.

## [0.9.0] - 2026-09-16

### Added
- `Presentation` op `Config`: veldlaag voor tabellen, groepedit en kaartlabels
  (`width`, `bulk_edit`, `map_label`, `kind`, `thousands_separator`). Wordt als
  `presentation` (camelCase) per property in `datamodel.schema.json`
  geëxporteerd, naast `unit`/`precision`. Velden zonder `Presentation` krijgen
  geen sleutel, dus bestaande consumers merken niets
  (`database/dj_extended_models.py`, `commands/export_datamodel_to_json_schema.py`).
- `ValidityPeriodMixin.start_date`/`end_date` dragen `Presentation(width=110, bulk_edit=True)`
  (`database/base_models/validity_period.py`).

## [0.8.0] - 2026-09-14

### Changed
- Rolnamen worden gevalideerd tegen `settings.PERMISSION_TREE` in plaats van
  tegen de handgeschreven `roles_list`. Elk project heeft die boom al; de lijst
  ernaast liep uit de pas. Zonder die setting geldt de oude lijst, dus bestaande
  consumers merken niets (`database/dj_extended_models.py`).
- `Roles` verbreedt van `Literal[...]` naar `str`: autocomplete op de
  `FPerm`/`TPerm`-kwargs verdwijnt, de runtime-controle wordt juist strenger
  (`database/dj_extended_models.py`).

### Added
- `build_claim_function_sql()` genereert de plpgsql-functie die rol-id's naar
  `x-hasura-allowed-roles` vertaalt uit diezelfde `PERMISSION_TREE`. Die
  overervingsgraaf stond voorheen een tweede keer met de hand in een migratie.
  De functie is `IMMUTABLE` en `PARALLEL SAFE`, zodat hij bruikbaar is in een
  `GENERATED ... STORED`-kolom (`database/claim_sql.py`).
- `BASE_MODEL_ROLES` vertaalt de rolnamen die de abstracte basismodellen
  hardcoderen (`project_read`, `project_edit`, `proj_read`) naar het
  vocabulaire van het eigen project. Nodig omdat rolnamen sinds deze release
  tegen `PERMISSION_TREE` gevalideerd worden: zonder vertaling kon een project
  met een ander vocabulaire de mixins niet meer importeren. Zonder de setting
  blijft elke naam zichzelf, dus bestaande consumers merken niets
  (`database/base_models/roles.py`).

## [0.7.1] - 2026-09-13

### Fixed
- `PolygonField`/`MultiPolygonField.pd_type_func` decodeerden geen WKB: een kolom
  met hex-EWKB-tekst (zoals `pd.read_sql` PostGIS-geometrie teruggeeft) crashte
  met "Non geometry data passed to GeoSeries constructor". Alle geometrie-velden
  gaan nu door één helper (`_to_geoseries`) die hex-EWKB, WKB-bytes, al
  gedecodeerde shapely-objecten, een bestaande `GeoSeries` en alleen-NULL
  kolommen accepteert — de `from_wkb`-velden crashten voorheen juist op al
  gedecodeerde objecten en op NaN (`database/dj_extended_models.py`).

## [0.7.0] - 2026-09-10

### Added
- `Field.placeholder` — optioneel placeholder-hint, getoond in een leeg
  invoerveld/select vóórdat een waarde gekozen is (bv. terwijl een
  `SelectField`'s server-gedreven opties nog laden). Puur een UI-hint, geen
  default-waarde (`forms/fields/Field.py`).

## [0.6.0] - 2026-09-09

### Added
- `OrderedListField` — formulierveld voor een herordenbare lijst die een vaste
  set verplichte velden combineert met vrij toe te voegen/verwijderen/
  verplaatsen "literal"-slots (een lege string voor een verplichte lege kolom,
  of tekst voor een vaste letterlijke waarde op een vaste positie)
  (`forms/fields/OrderedListField.py`). Bedoeld voor exportformaten met een
  per-organisatie configureerbare veldvolgorde, zoals de metfile-export.

## [0.5.2] - 2026-09-09

### Fixed
- `upsert_multiple_data` kan weer json-waarden wegschrijven. psycopg3 heeft geen
  dumper voor `dict`/`list`, dus `cursor.mogrify` viel om met
  "cannot adapt type 'dict' using placeholder '%t' (format: TEXT)" zodra een rij
  een `json`/`jsonb`-kolom vulde (raakt o.a. `install_db_default_records` met een
  `default_records()` die een configuratie-dict teruggeeft). De waarden van
  kolommen die in Postgres echt `json`/`jsonb` zijn worden nu in
  `psycopg.types.json.Json`/`Jsonb` gewikkeld. Bewust géén procesbrede
  `register_adapter(dict, Json)` zoals in psycopg2: die zou ook queries raken
  waar een dict juist geen JSON is. `None` blijft NULL en een al met
  `json.dumps` geserialiseerde `str` gaat ongewijzigd mee, dus bestaande
  aanroepen blijven werken.

## [0.4.0] - 2026-08-18

### Added
- `CsvFileParserField` — formulierveld dat een geüpload CSV-bestand parseert en
  een kolom-preview + parser-configuratie (delimiter, header, kolomtoewijzing)
  naar de wizard-UI stuurt (`forms/fields/CsvFileParserField.py`).
- `DateField` — datum-formulierveld met ISO-8601-validatie (`YYYY-MM-DD`).
- `forms/file_mixin.py` — gedeelde upload/bestandsafhandeling voor
  formuliervelden.
- `export_datamodel_to_json_schema` exporteert nu ook `_short`-velden.
- `SelectField(display="radio")` — render-hint zodat een (kleine, inline) optie-set
  als radiogroep i.p.v. dropdown getoond kan worden. Default (`None`) blijft dropdown.

### Fixed
- `OneToOneField` krijgt nu dezelfde `pd_type` / `pd_type_func` /
  `sql_alchemy_type` als `ForeignKey` (afgeleid via `foreign_related_fields`).
  Voorheen gaf een OneToOne back-reference (bv. `ww_data.waterway`) een
  `AttributeError` zodra de data_frames/pandas-laag de kolom castte.
- `export_datamodel_to_json_schema`: het `id`-veld van een `BaseEnumExtended`-
  model (de `OneToOneField` die het extended-enum-model aan zijn eigen base
  enum koppelt) werd geëxporteerd als `$ref` naar zichzelf, omdat de
  generieke "FK naar enum"-tak dat veld behandelde als een gewone verwijzing
  naar een los enum-model. Dat gaf een genuine self-reference in de JSON
  Schema (`enum_..._ext.properties.id.$ref == "#/$defs/enum_..._ext"`), die
  consumers als `GraphQueryBuilder` (waterworks-ui) terecht afwijzen als
  "Circular $ref detected". `id` wordt nu geëxporteerd als plain scalar
  primary key i.p.v. als relatie om te expanderen.

## [0.1.1] - 2026-05-18

### Added
- Hasura GraphQL permissions generator
  (`commands/hasura_permissions.py`, `database/permission_helper.py`)
  derives select/insert/update/delete permissions from Django model and
  field metadata.
- View-backed model classes under `rgs_django_utils/models/views/`:
  `HasuraTrackedView` (abstract) and `UserView` for exposing SQL views
  through Django + Hasura.
- Extra DB function/trigger installers in
  `database/install_db_functions_and_triggers.py`.
- Schema export now emits the JSON Schema keywords `unit`, `precision`,
  `docFull` and `modules` (read from `Config` / `TableDescription`),
  aligning with the `rgs-schema` custom-keyword conventions.
- `setup_django` honors the `PATH_TO_THISSITE_ENV` env var to locate
  the host project's settings file (e.g. `waterworks`).
- VSCode `launch.json` / `settings.json` for debugging the test app.
- `xlsxwriter`, `sqlalchemy` and `geoalchemy2` added as dependencies
  in `pixi.toml`.

### Changed
- Code-quality gate aligned across pre-commit, pixi and GitHub Actions:
  `tox -e ruff` was replaced by `tox -e quality`, which delegates to
  `pre-commit run --all-files`. The pixi task `quality` and the CI
  job now run the exact same checks as the local git hook (full ruff
  lint with the project's selected rules + ruff format + file-hygiene
  hooks), instead of CI only validating import order and format.
- `forms.api.GlobalError` is now defined locally as a Pydantic model
  instead of imported from `core.rgs_django_workflow`, removing a
  hidden dependency on the host project.
- Hasura presets are only emitted when at least one other column is
  writable for that role.
- Hasura `claims` no longer receive insert/update permissions.
- `setup_django.py` reworked: settings import path and host-project
  lookup via env file.
- `pixi.toml` switched to the newer `[workspace]` table; dev/prod
  split documented in the README.

### Fixed
- `profile_measurements` handling.
- Several Hasura preset generation issues.
- Various `ruff` format/lint findings.

## [0.1.0] - Initial

- Initial extracted version used by `waterworks` and `urbanworks` backends.
- Tooling baseline inherited from the `django-fsspec` gold-standard:
  pre-commit hooks (`ruff`, whitespace, yaml/toml), tox matrix covering
  Python 3.12/3.13 × Django 5.0/5.1/main, GitHub Actions CI with unit
  + quality jobs, dynamic version sourced from
  `rgs_django_utils.__version__`, and this `CHANGELOG.md`.

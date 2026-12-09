# Valkuilen bij Dependabot-PR's

Gegevens voor de skill `dependabot` (plugin `rgs-werkwijze`): wat in deze repo
anders loopt dan de algemene indeling. Een PR die een regel raakt krijgt de
groep of de handeling uit die regel. Vervang een regel die niet meer klopt;
vul niet aan.

| Wat                                          | Regel                                                                                             | Waarom                                                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| `pip`-PR                                     | Wijzigt alleen de ranges in de `pyproject.toml` van één pakket (`packages/…`). Werk `pixi.lock` daarna zelf bij en draai de tests van beide pakketten. | Dependabot kent `pixi.toml` en `pixi.lock` niet           |
| PR die een range van een pakket wijzigt      | Versie en `CHANGELOG.md` van dat pakket gaan in dezelfde PR mee.                                  | Regel voor elke wijziging aan een pakket; zie `CLAUDE.md` |
| Majors                                       | Genegeerd; met de hand.                                                                           | Template uit rgs-dev-config                               |

## Niet gedekt door Dependabot

- **De pixi-omgeving** (`pixi.toml`, `pixi.lock`): bumpen is handwerk met
  `pixi update`.

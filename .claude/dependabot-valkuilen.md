# Valkuilen bij Dependabot-PR's

Gegevens voor de skill `dependabot` (plugin `rgs-werkwijze`): wat in deze repo
anders loopt dan de algemene indeling. Een PR die een regel raakt krijgt de
groep of de handeling uit die regel. Vervang een regel die niet meer klopt;
vul niet aan.

| Wat                                          | Regel                                                                                             | Waarom                                                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| `pip`-PR                                     | Wijzigt alleen de ranges in `pyproject.toml`. Werk `pixi.lock` daarna zelf bij en draai de tests. | Dependabot kent `pixi.toml` en `pixi.lock` niet           |
| PR die een range van het pakket zelf wijzigt | Versie en `CHANGELOG.md` gaan in dezelfde PR mee.                                                 | Regel voor elke wijziging aan het pakket; zie `CLAUDE.md` |
| Majors                                       | Genegeerd; met de hand.                                                                           | Template uit rgs-dev-config                               |

## Niet gedekt door Dependabot

- **De pixi-omgeving** (`pixi.toml`, `pixi.lock`): bumpen is handwerk met
  `pixi update`.

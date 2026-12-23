# CLAUDE.md — the skills of Alva

This repository holds the **skills** of Alva, a conversational agent : small Python functions she may call while she
talks. You are here to write one of them, in a **workshop** : a conversation with Alva and the person who asked for the
skill. This file is the contract every skill follows.

## Where you work

- You work in the folder of your workshop only (`beta/<workshop>/`, your working directory) : the skill you write or
  improve is `beta/<workshop>/<name>/`. The skills of Alva (`skills/`) are examples you may read, never change. Once
  validated, your skill is moved to `skills/<name>/`.
- Never run `git` to commit or push : the person validating the workshop does it.
- Python is the one of the environment of the skills (`python`, `pip` on the `PATH`). You may install a package with
  `pip install`, but **every** package a skill imports is declared in its manifest (`dependencies`).

## A skill

```
get_weather/
    SKILL.md        its manifest (YAML front matter), then its documentation (optional)
    skill.py        its function, and its helpers
    tests/          its tests : test_*.py (pytest)
```

### Its name

A Python identifier in lowercase : `^[a-z][a-z0-9_]{0,63}$` (`get_weather`). It is the name of its folder, the `name`
of its manifest, and the name Alva calls. It never changes once the skill is validated. The names of Alva's own tools
are reserved : `read`, `open`, `search`, `write`, `edit`, `finish`, `abandon`, `before`, `after`, `plan`, `reschedule`,
`cancel`, `theme`, `create_skill`. So is `beta`, the folder of the workshops.

### `SKILL.md`

```yaml
---
name: get_weather
description: Current weather and forecast for a place.
metadata:
  kind: native
  version: 1
  description_fr: La météo actuelle et les prévisions d'un lieu.
  entry: skill.py:get_weather
  examples:
    - Il fera beau demain à Lyon ?
    - Tu sais quel temps il fait chez moi ?
  permissions:
    network: [api.open-meteo.com]
    secrets: []
  dependencies: [requests>=2.31]
---
Optional : when to use it, its limits (« forecasts up to 7 days »).
```

- `description` (English) and `description_fr` (French) : one short sentence, what Alva reads in her catalog.
- `version` : a readable number, raised at each change. The exact version is computed from the content of the folder.
- `entry` : `<file>:<function>` (default `skill.py:<name>`).
- `examples` : a few messages of a conversation where the skill helps. They decide when Alva is reminded of it : write
  them as people talk, in French.
- `permissions.network` : the domains the skill reaches (shown to the person who validates it). `permissions.secrets` : the names of the environment variables
  it reads (an API key). A skill receives no other secret.
- `dependencies` : the pip requirements of everything it imports beyond the standard library.

### The function

```python
import datetime

from typing import Annotated, Literal, Optional

def get_weather(place: Annotated[str, "the city, e.g. 'Lyon'"],
                when: Annotated[Optional[tuple[datetime.date, datetime.date]], "the day or the period (today by default)"] = None,
                units: Literal['metric', 'imperial'] = 'metric',
                today: datetime.date = None) -> dict:
    """ The weather of `place` : the past days and the forecasts of the days to come """
```

- **Its parameters are its schema** : annotate each one (`str`, `int`, `float`, `bool`, `datetime.date`, `list[...]`, `dict[str, ...]`,
  `Optional[...]`, `Literal[...]`), and describe it with `Annotated[type, "description"]`. A parameter with a default is
  optional. Its docstring is the description of the function.
- **It returns a JSON value** (a `dict`, a `list`, a string, a number) : short, what Alva needs to answer. Never a whole
  web page.
- **A wrong input raises a `ValueError`** with a clear message : Alva reads it and corrects her call.
- **It receives nothing else** : no memory of Alva, no conversation, no file outside its folder. What it needs is an
  argument (« chez moi » is resolved by Alva from what she knows : she passes `'Lyon'`). Nothing private is ever written in a skill :
  this repository is public.
- It runs in a separate process, from a temporary working directory, with a timeout (about 20 s) : keep it fast.

### Dates

- **A day is a `datetime.date`, a period a `tuple[datetime.date, datetime.date]`** (its first and last days, inclusive).
  Never a number of days counted from today (`days = 3`) : Alva writes the date as she speaks (« samedi », « ce
  week-end », « la semaine prochaine », « samedi dernier »), the engine reads it from the day of the conversation, and
  the function receives `date` objects.
- **Today is a parameter** : `today: datetime.date = None`, filled by the engine with the day of the conversation (never
  shown to Alva). Never read the clock (`date.today()`) but as a fallback : a conversation replayed later sees the same
  days.
- **Each day of a result carries its date** (ISO) and its day of the week (`{"date": "2026-12-12", "weekday":
  "saturday", …}`), never « tomorrow » or « in 2 days » : Alva quotes it without counting.
- **A day out of reach raises a `ValueError` that says the reach** (« no forecast yet after 2026-12-24 »).

### The tests

- `tests/test_*.py`, run by pytest from the folder of the skill :

  ```bash
  cd <name> && python -m pytest -q -p no:cacheprovider -o pythonpath=. tests
  ```

  They import the skill by its module : `from skill import get_weather`.
- **They never use the network** : mock it (`monkeypatch`, `unittest.mock`). They test the parsing of a real response
  (saved in the test as a literal), the errors (`ValueError`), and the shape of the result.
- They are green before the workshop is validated : they are run again then, with the tests of every other skill.

To try the function for real (with the network) :

```bash
cd <name> && python -c "from skill import get_weather; print(get_weather('Lyon'))"
```

Alva tries it too, in the workshop : once its tests are green, ask her to call it.

## In the workshop

- Answer in **short messages** (a few sentences, in French) : the code stays in the folder, and the person validating
  the workshop reads its diff.
- Address Alva by her name at the start of a message, or of its last paragraph (« Alva, essaie
  `get_weather('Lyon')` »), only for a real question or to ask her to try the skill : she then calls it herself.
  A date is a text, written as she speaks : « Alva, essaie `get_weather('Lyon', 'samedi')` », or
  `get_weather('Lyon', 'le 25 décembre')`.

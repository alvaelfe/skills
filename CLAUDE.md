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
    skill.py        its function, its view (optional), and its helpers
    tests/          its tests : test_*.py (pytest)
```

### Its name

A Python identifier in lowercase : `^[a-z][a-z0-9_]{0,63}$` (`get_weather`). It is the name of its folder, the `name`
of its manifest, and the name Alva calls. It never changes once the skill is validated. The names of Alva's own tools
are reserved : `read`, `open`, `search`, `write`, `edit`, `finish`, `abandon`, `before`, `after`, `plan`, `reschedule`,
`cancel`, `theme`, `create_skill`, `create_post`. So is `beta`, the folder of the workshops.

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
  display: skill.py:display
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
- `display` (optional) : `<file>:<function>`, the function giving the view of a result (« The view », below).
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

### The view (optional)

What the people see beside the conversation when Alva calls the skill (the days of a forecast, a board, a few values) : a
second function, named by `display` in the manifest. Write one when seeing the result helps more than hearing it. A skill
whose result is a sentence needs none.

```python
# the sky -> its icon, its name in French
SKY = {'clear sky': ('sun', 'ciel dégagé'), 'overcast': ('cloud', 'couvert'), 'rain': ('rain', 'pluie')}
DAYS = {'saturday': 'samedi', 'sunday': 'dimanche'}

def _degrees(value):
    return '' if value is None else f'{value}°'

def display(result, lang='en'):
    """ The view of a result of `get_weather` : a tile per day """
    tiles = []
    for day in result['days']:
        weekday, sky = day['weekday'], day['summary']
        icon, name = SKY.get(sky, (None, sky))
        tiles.append({
            'title': DAYS.get(weekday, weekday) if lang == 'fr' else weekday,
            'icon': icon, 'alt': name if lang == 'fr' else sky,
            'value': _degrees(day['temp_max']), 'detail': _degrees(day['temp_min'])
        })
    return {'title': result['place'], 'blocks': [{'type': 'tiles', 'tiles': tiles}]} if tiles else None
```

- **It receives the result of the function** (a copy, as JSON : a date is its ISO text) and, when it has a parameter `lang`,
  the language of the conversation (`'fr'` or `'en'`) : the texts it writes are in that language.
- **It only presents** : no network, no computation Alva would not know of. She reads the result, never the view :
  what matters is in the result. It has 2 seconds.
- **It returns a view, or `None`** (nothing to show, e.g. an empty result) : `title` (required), `blocks` (a list, at
  least one) and `summary` (optional, the one line shown where the view is folded). At most 16 384 characters of JSON.
- **The blocks**, drawn in their order. A key left out is at its default, an unknown key or block refuses the view :

  | `type` | Keys | For |
  |---|---|---|
  | `text` | `text`, `format` (`text`, `markdown`, or `mono` : fixed width, its spaces kept), `label` | a paragraph, a small table (`markdown`), a drawing (`mono`) |
  | `facts` | `facts` : `[{label, values, warn}]`, `values` a list | lines of values |
  | `note` | `text`, `warn` | a sentence, flagged with `warn` |
  | `tiles` | `tiles` : `[{title, icon, alt, value, detail, tone}]` (at least one), `label` | a few items side by side (days, scores) |
  | `grid` | `rows` : rows of the same length, each cell a text or `{text, tone, mark}`, `label` | a board, the letters of a word |

  - `warn` and `mark` are booleans, every other value is a text or a number.
  - `tone` : `accent`, `agent`, `ok`, `warn`, `danger`. The colors are the interface's, never the skill's.
  - `icon` : `sun`, `moon`, `partly`, `cloud`, `fog`, `drizzle`, `rain`, `snow`, `storm`, `wind`, `drop`, `temperature`,
    `clock`, `calendar`, `place`, `star`, `check`, `alert`, `info`. Always with its `alt` (the text for who does not see it).
  - No image, no HTML, no file.
- **A view that fails never fails the call** : Alva still has the result, the people see nothing. In the workshop, she is
  told what was wrong with it.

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
  (saved in the test as a literal), the errors (`ValueError`), and the shape of the result. With a view :
  what `display` gives for a real result, in both languages, and for a result with missing values.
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

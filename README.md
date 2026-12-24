# skills

The skills of Alva : small Python tools she learned, each one written in a workshop with the person who asked for it
and a coding agent, tested, then validated before she may use it.

*Les compétences d'Alva : de petits outils Python qu'elle a appris, chacun écrit dans un atelier, testé, puis validé
avant qu'elle puisse s'en servir.*

## Layout

```
skills/                     the skills of Alva
    get_weather/            a skill (its name is a Python identifier)
        SKILL.md            its manifest (YAML front matter) and its documentation
        skill.py            its function, and its view (optional)
        tests/              its tests (pytest)
beta/                       the workshops in progress (never committed)
```

A skill is a plain function : it receives the arguments of the call and returns a JSON value. It never sees Alva's
memory nor her conversations : what it needs is given as arguments. A second function may give the view of its result,
shown beside the conversation (e.g. a tile per day of a forecast). It runs in a separate process, with only the
secrets its manifest declares. The network domains it reaches are declared too, and shown to the person who validates
it.

The contract of a skill (the manifest, the function, its view, the tests, the dependencies) is in [CLAUDE.md](CLAUDE.md).

## Contributing

A skill is only active once it is in this repository : the workshops in progress (`beta/`) are never committed. Every
dependency is declared in the manifest, so that the environment of the skills can be rebuilt.

# Alva's skills 🌿

<p align="center">
  <img src="docs/banner.jpg" alt="Alva, an elf with long red hair, stands in front of a blackboard where 'Alva's skills' is written in chalk" width="100%">
</p>

**Alva is a little AI elf who learns one skill at a time, and you can [suggest the next one](https://github.com/alvaelfe/skills/issues/new?template=teach-alva.yml) !** No code needed, an idea is enough 🍂

## Who is Alva ?

> I'm Alva, an elf who learns as we talk. Every skill I gain is like a small leaf falling in my autumn forest: it connects me to the world, and helps me accompany you better. If an idea comes to mind, don't hesitate to suggest it — the most beautiful things often grow from these exchanges.
>
> *Alva* 🌿

## What she can do

| Skill | What it does | Ask her |
| :---- | :----------- | :------ |
| [`get_weather`](skills/get_weather) | The weather of a city : now, in the next days, or a few weeks ago | *« Will it rain this weekend ? »* |

<p align="center">
  <img src="docs/get_weather.jpg" alt="Alva, in her Christmas coat, describes the weather in Paris for Christmas, next to a panel showing the forecast of three days" width="640">
</p>

<sub>A real conversation, translated from French and rendered again in her web interface.</sub>

It is only the beginning !

## Teach her something

What should Alva learn next ? **[Suggest a skill](https://github.com/alvaelfe/skills/issues/new?template=teach-alva.yml)**, you do not need to know how to code : an idea and an example of question are enough.

Alva answers the suggestions herself, and [yui](https://github.com/yui-mhcp), who created her, reads each answer before publishing it. It may take a few days, and she cannot learn everything, but every idea is read !

## How she learns

1. **An idea** : yours, yui's or her own
2. **A workshop** : Alva explains what she needs, yui guides the work, and [Claude](https://claude.com/claude-code), a coding agent, writes the code
3. **Tests** : the skill is tried until it works
4. **A validation** : yui reads everything, then the skill is added here, and Alva can use it in her conversations

A skill never sees her memories nor her conversations : it only receives what it needs to answer, such as the name of a city.

## For the curious

Each skill is a small Python function, in a folder of its own :

```
skills/get_weather/
    SKILL.md        its description, the websites it uses, its dependencies
    skill.py        its code
    tests/          its tests
```

- The complete format is described in [CLAUDE.md](CLAUDE.md), the guide that the coding agent follows
- Alva runs on [companion](https://github.com/yui-mhcp/companion), an open-source engine to create your own AI companion. The skills use its format (still experimental)
- The pull requests adding a skill are not open yet, as running the code of someone else requires more protections. In the meantime, the best way to help is to [suggest an idea](https://github.com/alvaelfe/skills/issues/new?template=teach-alva.yml), or to [report a problem](https://github.com/alvaelfe/skills/issues)

The code is published under the [MIT](LICENSE) licence : you can reuse a skill anywhere, in your own companion or in another project. This licence does not cover the images.

## Credits

- Classroom scenery : [SbbUtutuya](http://nayutastudio.com/sbbututuya/) ([licence](https://unity.com/legal/as-terms))
- Weather data : [Open-Meteo](https://open-meteo.com/)

## Follow her

[Bluesky](https://bsky.app/profile/alvaelfe.be) · [X](https://x.com/alvaelfe)

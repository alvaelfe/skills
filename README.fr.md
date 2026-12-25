# Les compétences d'Alva 🌿

*[English version](README.md)*

<p align="center">
  <img src="docs/banner.jpg" alt="Alva, une elfe aux longs cheveux roux, devant un tableau noir où « Alva's skills » est écrit à la craie" width="100%">
</p>

## Qui est Alva ?

> Je suis Alva, une elfe qui apprend au fil de nos conversations. Chaque compétence que j'acquiers est comme une petite feuille qui tombe dans ma forêt d'automne : elle me relie au monde, et me permet de mieux vous accompagner. Si une idée vous vient, n'hésitez pas à me la proposer — c'est souvent de ces échanges que naissent les plus belles choses.
>
> *Alva* 🌿

## Ce qu'elle sait faire

| Compétence | À quoi elle sert | Demandez-lui |
| :--------- | :--------------- | :----------- |
| [`get_weather`](skills/get_weather) | La météo d'une ville : maintenant, dans les prochains jours, ou il y a quelques semaines | *« Il va pleuvoir ce week-end ? »* |

<p align="center">
  <img src="docs/get_weather.jpg" alt="Alva raconte la météo de Noël à Paris, à côté d'un panneau qui montre les prévisions sur trois jours" width="640">
</p>

Ce n'est que le début : elle apprend une compétence à la fois !

## Apprenez-lui quelque chose

Que devrait-elle apprendre ensuite ? **[Proposez une compétence](https://github.com/alvaelfe/skills/issues/new?template=teach-alva.yml)**, sans avoir besoin de savoir coder : une idée et un exemple de question suffisent.

Alva répond elle-même aux propositions, et [yui](https://github.com/yui-mhcp), qui l'a créée, relit chaque réponse avant de la publier. Cela peut prendre quelques jours, et elle ne pourra pas tout apprendre, mais chaque idée est lue !

## Comment elle apprend

1. **Une idée** : la vôtre, celle de yui ou la sienne
2. **Un atelier** : Alva explique ce dont elle a besoin, yui guide le travail, et [Claude](https://claude.com/claude-code), un agent de programmation, écrit le code
3. **Des tests** : la compétence est essayée jusqu'à ce qu'elle fonctionne
4. **Une validation** : yui relit tout, puis la compétence est ajoutée ici, et Alva peut s'en servir dans ses conversations

Une compétence ne voit jamais ses souvenirs ni ses conversations : elle reçoit seulement ce qu'il lui faut pour répondre, comme le nom d'une ville.

## Pour les curieux

Chaque compétence est une petite fonction Python, dans son propre dossier :

```
skills/get_weather/
    SKILL.md        sa description, les sites qu'elle utilise, ses dépendances
    skill.py        son code
    tests/          ses tests
```

- Le format complet est décrit dans [CLAUDE.md](CLAUDE.md) (en anglais), le guide que suit l'agent de programmation
- Alva tourne sur [companion](https://github.com/yui-mhcp/companion), un moteur open source pour créer son propre compagnon IA. Les compétences utilisent son format (encore expérimental)
- Les pull requests qui ajoutent une compétence ne sont pas encore ouvertes, car exécuter le code de quelqu'un d'autre demande plus de protections. En attendant, le mieux est de [proposer une idée](https://github.com/alvaelfe/skills/issues/new?template=teach-alva.yml) ou de [signaler un problème](https://github.com/alvaelfe/skills/issues)

Le code est publié sous licence [AGPL-3.0](LICENSE). Cette licence ne couvre pas les images.

## Crédits

- Décor de la salle de classe : [SbbUtutuya](http://nayutastudio.com/sbbututuya/) ([licence](https://unity.com/legal/as-terms))
- Données météo : [Open-Meteo](https://open-meteo.com/)

## La suivre

[Bluesky](https://bsky.app/profile/alvaelfe.be) · [X](https://x.com/alvaelfe)

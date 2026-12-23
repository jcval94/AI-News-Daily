# Auditoría de evidencia, pregunta por pregunta

Pedida por José Carlos el 23 dic 2026. En la tercera ronda a ciegas la revisión que eligió fue la única que
auditaba la evidencia, pero no sabía dónde ponerla en su proceso. Va aquí: **al responder cada pregunta
interesante, antes de escribir el guion**. Sirve para dos cosas: que el guion no diga nada que no se sostenga y que
él aprenda al buscar.

## Dónde encaja en cada repo

- **DataCollectionMov (AI Discovery Labs):** cada pregunta del banco de `question-forge` ya trae
  `external_context` con su estado. La auditoría se hace al responder cada pregunta, junto a la aprobación científica,
  nunca en su lugar. Las preguntas y sus afirmaciones salen de su expediente; no se escriben de nuevo aquí.
- **AI-News-Daily:** el `claim_ledger` del `episode_plan.json` es la lista de afirmaciones. `guion.py importar` las
  trae a `## Afirmaciones`; `guion.py auditar guion.md` revisa que cada cifra del guion esté en una de ellas.
- **Guion a mano:** escribe `preguntas.md` con la plantilla y audítalo antes de redactar.

## Formato

```markdown
# Auditoría de evidencia · nombre del episodio

## Pregunta: ¿La pregunta interesante, tal como se la harías a alguien?
> respuesta: La respuesta en una frase, con la cifra si la hay.
> aprendi: Lo que no sabías antes de buscarlo (para ti, no para el guion).
- c1: Lo que dice la fuente, en tus palabras | fuente: enlace o archivo | estado: verificado | limites: qué no prueba
- pendiente: Lo que no pudiste comprobar y contra qué fuente revisarlo
```

`python .claude/skills/guion/scripts/guion.py auditar preguntas.md` marca cada pregunta como:

- **sostenida:** tiene respuesta y todas sus afirmaciones están verificadas, con fuente y límites;
- **a medias:** falta una fuente, unos límites, una verificación, o queda algo pendiente;
- **sin sostén:** no tiene respuesta, no tiene afirmaciones, o la respuesta dice una cifra que ninguna afirmación
  respalda.

Sale con 0 si todas están sostenidas y con 2 si no. Con `guion.md` hace lo mismo escena por escena. Las afirmaciones
de las preguntas sostenidas pasan tal cual a `## Afirmaciones` del guion.

## Reglas

- La respuesta cabe en una frase. Si no cabe, la pregunta todavía no está contestada.
- Nunca inventes una fuente ni completes una cifra de memoria: va como pendiente.
- «Lo que aprendí» es para él. No va al guion salvo que él lo pida.
- La auditoría no decide qué entra al video ni sustituye las aprobaciones de cada repo.

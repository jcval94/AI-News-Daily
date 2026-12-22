# Ronda a ciegas de guiones

Compara, sin decir quién escribió qué: el original de José Carlos, Claude con la skill de guion, OpenAI con la skill
y OpenAI sin ella (mismo pedido; solo cambia la skill). La versión de Claude y la página de calificación se arman
fuera de este repo; aquí corre solo la parte de OpenAI, con la llave que ya usa el pipeline.

- `pruebas.json`: cada prueba, su material y el pedido exacto.
- `material/`: guiones importados con la skill (`guion.py importar`) y el informe de reglas fijas.
- `correr.py`: llama a OpenAI con tope de gasto; no corre sin `AUTORIZO.json`.
- `.github/workflows/ronda-guiones.yml`: corre `correr.py` cuando cambia `AUTORIZO.json` en esta rama y guarda
  `salidas/` en la misma rama.

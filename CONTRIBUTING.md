# Cómo contribuir

Gracias por tu interés. Este proyecto nació en un hackathon y prioriza un flujo de demo que nunca falle.

## Antes de abrir un cambio

1. Corre las pruebas (ver «Pruebas» en el [README](README.md)); todas deben pasar.
2. Si tocas una regla de un programa, cita la fuente oficial y su fecha de lectura en `motor/rules.py`, y actualiza [docs/caminos-requisitos.md](docs/caminos-requisitos.md). No se aceptan cifras sin fuente.
3. Si agregas una ruta de API que entrega o modifica datos de casos, debe exigir la sesión de la oficina; `pruebas/seguridad.py` lo comprueba.

## Convenciones

- Textos para personas en español, en «tú», con frases cortas y sin jerga; nunca se promete un subsidio.
- Identificadores de código en inglés o como ya estén en el archivo.
- Mensajes de commit con [Conventional Commits](https://www.conventionalcommits.org/es/).
- Secretos solo en `.env` (fuera de git). No subas expedientes ni datos de personas reales.
- Sin dependencias nuevas salvo que resuelvan algo que no se puede hacer con lo que hay.

## Dónde ayudar

El backlog priorizado está en [docs/estrategia.md](docs/estrategia.md). Lo más valioso hoy: mantener al día reglas y llamados, y validar la orientación con una Oficina de Vivienda real.

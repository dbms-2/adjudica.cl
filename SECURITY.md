# Seguridad

Este es un prototipo. La demo pública usa casos de ejemplo y una cuenta de oficina de demostración: **no ingreses datos reales de personas**.

## Reportar un problema

Si encuentras una vulnerabilidad, no abras un issue público con los detalles. Usa «Report a vulnerability» en la pestaña *Security* del repositorio (aviso privado de GitHub) y describe cómo reproducirla.

## Qué está cubierto hoy

- La bandeja de casos exige sesión en el servidor y cada sesión solo ve su comuna.
- Límites de frecuencia y de tamaño por conexión; topes diarios para modelo y voz.
- La lectura en voz alta solo acepta textos firmados por el servidor.
- Las métricas son anónimas: contadores y categorías de una lista cerrada.
- `pruebas/seguridad.py` reúne 67 casos de abuso y privacidad.

## Qué falta para un uso real

Cuentas por funcionario con claves almacenadas como hash, cifrado de expedientes en reposo, política de retención y borrado, y una revisión externa. Ver [docs/estrategia.md](docs/estrategia.md).

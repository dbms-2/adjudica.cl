# Seguridad

Este es un prototipo. La demo pública usa casos de ejemplo y cuentas de oficina de demostración, sin clave: **no ingreses datos reales de personas**.

## Reportar un problema

Si encuentras una vulnerabilidad, no abras un issue público con los detalles. Usa «Report a vulnerability» en la pestaña *Security* del repositorio (aviso privado de GitHub) y describe cómo reproducirla.

## Qué está cubierto hoy

- La bandeja de casos exige sesión en el servidor y cada sesión solo ve su comuna. Hay una cuenta por comuna (`funcionario.<comuna>`).
- La clave de la oficina no está en el código: si `OFICINA_CLAVE` está definida en el servidor, se exige (comparación en tiempo constante y límite de intentos por conexión y por usuario). Si no lo está, el servidor queda en modo demostración, **sin clave**, y lo avisa al arrancar, en `--revisar` y en `/api/salud`: en ese modo cualquiera puede abrir cualquier bandeja, así que no debe haber datos reales.
- Límites de frecuencia y de tamaño por conexión; topes diarios para modelo y voz.
- La lectura en voz alta solo acepta textos firmados por el servidor.
- Las métricas son anónimas: contadores y categorías de una lista cerrada.
- `pruebas/seguridad.py` reúne 71 casos de abuso y privacidad.

## Qué falta para un uso real

Cuentas por funcionario (hoy la cuenta es de la comuna y la clave, cuando se exige, es una sola para todas) con claves almacenadas como hash, cifrado de expedientes en reposo, política de retención y borrado, y una revisión externa. Ver [docs/estrategia.md](docs/estrategia.md).

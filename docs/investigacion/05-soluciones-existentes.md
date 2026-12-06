# 05 · Qué existe ya para orientar a las familias y qué queda libre

Fecha de la revisión: 6 de diciembre de 2026. Marcas: **[V]** leí o probé la fuente; **[R]** solo resumen de buscador, fuente no abierta; **[I]** inferencia mía. «Parte interesada» = cifra de MINVU, CChC, gremio o del propio dueño del producto.

## Lo esencial

1. **Ya hay dos asistentes de subsidios en Chile, y uno es del entorno del auspiciador.**
   - El MINVU tiene un «Asistente Virtual MINVU» con IA generativa en su página de Atención Ciudadana. Lo probé. Está «en periodo de prueba» [V].
   - Déficit Cero (fundada por TECHO y la CChC) tiene «Minga», asistente virtual de subsidios en su Red por la Vivienda y la Ciudad. Exige registro; no lo probé [V que existe].
2. **Un «chatbot que explica subsidios con RAG» no es novedad.** Sería el tercero. Frente al jurado se cae con una sola pregunta: «¿en qué se diferencia del que ya tiene el MINVU?».
3. **Lo que ninguno hace está medido.** El asistente del MINVU me respondió por escrito que no tiene: el estado de un proyecto o comité, la oferta DS19 con cupos por comuna, el cálculo de ahorro y puntaje, ni la nómina de entidades patrocinantes [V]. Ahí están los huecos.
4. **La demanda de orientación existe.** 8,77 millones de «usuarios» en la Ventanilla Única Social entre mayo y diciembre de 2025 [V, parte interesada]; más de 40 mil inscritos en 2025 en la plataforma de Déficit Cero [V, parte interesada]; un tutorial del MINVU con 183 mil vistas y un reportaje sobre lucro con subsidios con 298 mil [V].

## 1. Canales oficiales

### 1.1 Asistente Virtual MINVU (probado)

- Dónde: widget flotante en [minvu.gob.cl/atencion-ciudadana](https://www.minvu.gob.cl/atencion-ciudadana/). No aparece en la portada ni en «Postulaciones» (revisé el HTML de las tres) [V, 06-12-2026].
- Tecnología: iframe de Microsoft Copilot Studio; el bot se llama `agenteminvu` [V, HTML de la página].
- Sin ClaveÚnica ni registro. Solo texto. Aviso fijo: «respuestas generadas por IA… pueden contener errores» [V].
- No encontré anuncio oficial ni fecha de lanzamiento. Las notas del MINVU sobre modernización (29-12-2025) no lo nombran [V].
- Prueba con tres preguntas genéricas (transcripción completa en `datos/vivienda/soluciones_existentes/prueba-asistente-minvu-2026-12-06.md`):

| Pregunta | Qué respondió | Qué faltó |
| --- | --- | --- |
| Tramo 60 %, arrienda en Maipú, $1 millón ahorrado: ¿a qué postulo y cuándo? | DS52 y DS1; fechas de llamados 2026 ya cerrados; tramos de precio | No verifica si el ahorro alcanza. No menciona DS49 ni DS19. No dice qué hacer mientras tanto. Sin fuente |
| Comité DS49 hace 6 años: ¿en qué va? ¿Qué DS19 con cupos hay en Maipú? | «No cuento con su estado ni con un plazo»; «no cuento con un listado actualizado». Deriva a formulario y a la sala de ventas | Todo lo que la familia necesita |
| Madre sola, 2 hijos, tramo 40 %: ¿ahorro mínimo y puntaje? ¿Qué entidad patrocinante en Puente Alto? | «Los documentos disponibles no permiten determinar tu ahorro mínimo exacto… ni calcular cuántos puntos». «Tampoco cuento con una nómina vigente» | Cálculo y nómina. Deriva al 600 901 11 11 |

- Tiempo de respuesta observado: 20 a 40 segundos [V]. Tres preguntas no son una evaluación; las respuestas pueden variar.

### 1.2 Minvu Conecta y «Nuevo Minvu Conecta»

Fuente: [Cuadernillo N.° 5, MINVU, enero de 2026](https://www.minvu.gob.cl/wp-content/uploads/2026/01/6_-Nuevo-Minvu-Conecta.pdf) [V, parte interesada]. Copia en `datos/vivienda/soluciones_existentes/`.

- Qué es hoy: registro de demanda habitacional con cerca de 2,5 millones de registros. Lo usan 216 municipalidades, 229 entidades patrocinantes, 190 entidades de gestión rural y 939 funcionarios.
- Cobertura municipal desigual: Región Metropolitana 20 de 52 (38 %); Arica y Parinacota 0 de 4; La Araucanía y Los Ríos 100 %.
- Qué promete: Ficha Única Ciudadana (historial, estado de gestiones, sugerencias de postulación, «incluso postulación automática»), asistente virtual telefónico 24/7 que pide el RUT y deriva a un funcionario, y un portal que vincule oferta y demanda.
- El caso de «María» es un ejemplo de diseño. El documento no dice que el asistente telefónico esté en operación. **No confirmado.**
- Problemas que el propio MINVU reconoce ahí:
  - «Muchos carecen de correo electrónico». «El problema es la brecha y el analfabetismo digital».
  - Adultos mayores postulan a DS1 tramo 2, que exige crédito al que no acceden. «La plataforma debería recomendar proactivamente caminos más realistas».
  - La respuesta común a las familias era «busque una entidad».
  - Venta de antigüedad de comités para ganar puntaje.
- Acceso ciudadano: [minvuconecta.minvu.cl](https://minvuconecta.minvu.cl/) redirige a un ingreso; según prensa de 2022 pide RUT y número de documento y es solo informativo [R]. No entré.

### 1.3 Resto de canales oficiales

| Canal | Qué hace | Qué no hace | Evidencia |
| --- | --- | --- | --- |
| Minvu Aló 600 901 11 11 | Consultas por teléfono | Atiende lunes a jueves 8:30–16:00 y viernes 8:30–14:00 | [V] [Atención Ciudadana](https://www.minvu.gob.cl/atencion-ciudadana/) |
| Formulario de contacto y OIRS | Reclamos, consultas, atención presencial | Sin plazo visible de respuesta | [V] misma página |
| [Postulación en línea](https://www.minvu.gob.cl/postulaciones-y-reservas/) | Postular a DS52, DS1 y DS49 individual; reserva de hora | No orienta; requiere ClaveÚnica para postular | [V] |
| [Encuentra tu vivienda](https://encuentratuvivienda.minvu.cl/) | Buscador de viviendas nuevas de hasta 3.000 UF para DS1 tramos 2 y 3. 4.434 viviendas al lanzarse | No cubre DS49. Es una aplicación JavaScript; no vi el listado | [V] [MINVU, 11-07-2025](https://www.minvu.gob.cl/noticia/minvu-presenta-nuevo-portal-de-oferta-inmobiliaria-destinado-a-familias-beneficiarias-del-subsidio-para-sectores-medios/), parte interesada |
| [Inscripción DS19](https://www.minvu.gob.cl/nuevo-sistema-de-inscripcion-programa-de-integracion-social-y-territorial-ds19/) | Llamados públicos por proyecto en el sitio de cada SERVIU, cuando la obra llega a 10 % de avance | Exige RUT y ClaveÚnica. No hay un visor nacional único de cupos | [V] |
| [Portales de proyectos](https://www.minvu.gob.cl/beneficio/vivienda/portales-de-proyectos/) | El MINVU deriva la búsqueda de oferta a portales privados: Enlace Inmobiliario, subsidios.cl, TocToc, Portalinmobiliario, Goplaceit, usatusubsidio, hipotecariofacil, porfinmihogar | El Estado no consolida la oferta | [V] |
| [Ventanilla Única Social](https://www.ventanillaunicasocial.gob.cl/) | Con ClaveÚnica cruza RSH y registros con las reglas de más de 130 prestaciones y lista «beneficios potenciales»; «Mis trámites» con estado | Exige ClaveÚnica. Integra «ciertos subsidios habitacionales»; la mayoría de los de vivienda son enlaces. No explica ni acompaña | [V] [PNUD y MDSF, diciembre de 2025](https://www.undp.org/sites/g/files/zskgke326/files/2026-03/informe_ventanilla_unica_social_pdf_0.pdf), parte interesada |
| [ChileAtiende](https://www.chileatiende.gob.cl/) | Fichas por subsidio, call center 101, videoatención, sucursales | No hallé asistente con IA ni widget de chat en la portada | [V] HTML de la portada, 06-12-2026 |
| Registro Social de Hogares | Cartola y actualización de datos (hoy dentro de la Ventanilla) | — | [V] que el sitio responde; no entré |
| Campaña [Postula Seguro](https://www.minvu.gob.cl/postula-seguro) y guía contra estafas | Advierte que postular es gratis | Es folleto, no verificador | [R] |
| «Escuela de Vivienda y Subsidio» de SERVIU | Capacitación a familias y comités | Sin cifras | [V] [CNN Chile](https://www.cnnchile.com/pais/gobierno-lanza-escuela-de-vivienda-y-subsidio/), sin fecha |

Uso de la Ventanilla Única Social, mayo a diciembre de 2025 [V, parte interesada]: 8.774.486 «usuarios» (dispositivos, no personas), 17.861.915 sesiones, 70 % desde teléfono móvil.

### 1.4 Quejas y fallas documentadas

- Dirigentes de 35 comunas de la Región Metropolitana: versiones distintas según la oficina; piden un solo lugar de consulta ([SERVIU Metropolitano, 30-08-2025](https://serviumetropolitana.minvu.gob.cl/wp-content/uploads/2025/10/Sistematizacion-dialogo-regional.pdf)) [citado del informe del equipo; no reabierto].
- Estafas: prisión preventiva en agosto de 2026 por falsos cupos en Alto Hospicio; pagos de $300 mil a $12 millones por víctima [R, T13 03-08-2026]. Más de 400 familias en Curicó [R, solo titular].
- Atrasos en pagos de DS1 y DS49 desde marzo de 2025 [R, CIPER 01-09-2025].
- Subsidios sin aplicar: 44.243 subsidios individuales entre 2021 y 2026 [R, [Cámara de Diputados, 15-09-2026](https://www.camara.cl/cms/2026/09/15/presupuesto-habitacional-comision-analiza-efectos-en-subsidios-y-vivienda/); el sitio bloqueó la lectura]. **Cifra clave sin verificar.**

### 1.5 No encontrado o no revisado

- «Mi Minvu», app móvil del MINVU, «Aló SERVIU» como marca: no encontrados.
- Banco de suelo y nómina pública de proyectos DS49: no revisados.
- Oficinas municipales de vivienda: sin catastro; solo sé que 216 municipios tienen acceso a Minvu Conecta.

## 2. Privados y sociedad civil

| Producto | Qué hace | Qué no hace | Evidencia |
| --- | --- | --- | --- |
| **Red por la Vivienda y la Ciudad + «Minga»** (Déficit Cero) | Información de subsidios, cursos, talleres en línea, boletín y asistente virtual «Minga». Sección auspiciada por Sodimac | Minga exige registro con nombre, correo y WhatsApp. No la probé. No vi oferta de proyectos ni estado de casos | [V] [redviviendayciudad.cl](https://redviviendayciudad.cl/); el HTML carga Botpress. Más de 40 mil inscritos en 2025 [V, [CHV 23-12-2025](https://www.chilevision.cl/partners-chv/mas-de-40-mil-personas-buscan-orientacion-para-enfrentar-la-crisis-habitacional-cifra-record-en-2025/amp/), contenido pagado, parte interesada] |
| Plan Local (Déficit Cero) | Datos georreferenciados de suelo y norma para municipios de su red | No es para familias | [R] Pauta 24-06-2025; el sitio es una aplicación que no pude leer |
| [subsidios.cl](https://subsidios.cl/) (Zonapropia) | Vitrina de proyectos con subsidio (56 listados, casi todos DS19), «Matchogar» por renta, asesor que llama | Es captación de clientes para inmobiliarias. No cubre DS49 colectivo | [V] sitio, 06-12-2026. «Más de 5 mil personas» ayudadas [V, El Dínamo 10-03-2022, parte interesada] |
| TocToc, Portalinmobiliario, Enlace Inmobiliario, Goplaceit | Páginas de propiedades «con subsidio» | Venden; no evalúan elegibilidad | [V] que el MINVU los enlaza. Enlace bloqueó la lectura (403) |
| Casaverso y «Vivi» (BancoEstado) | Búsqueda de viviendas nuevas, simulador hipotecario con y sin subsidio, preaprobación; Vivi es guía con IA | Vivi «no toma decisiones de crédito ni entrega recomendaciones personalizadas». Más de 100 proyectos y 8 inmobiliarias al lanzarse | [V] [El Mostrador, 12-12-2025](https://www.elmostrador.cl/mercados/2025/12/12/casaverso-bancoestado-lanza-plataforma-digital-para-acompanar-la-compra-de-la-casa-propia/). El sitio bloqueó la lectura |
| TECHO-Chile, Fundación Vivienda, Urbanismo Social | Trabajo en terreno con comités y campamentos | No hallé herramienta digital para familias | Búsqueda sin resultados. **No confirmado** |
| LIDZ, Bet4Home, proptech | Búsqueda por WhatsApp; acceso para trabajadores | No hallé foco en subsidios | [R] |
| Bots de WhatsApp de subsidios | — | No hallé ninguno, oficial ni privado | El único canal de WhatsApp citado es difusión de SERVIU para DS19 [R] |

**Señal de demanda en YouTube** [V, búsqueda del 06-12-2026]:

| Video | Canal | Vistas |
| --- | --- | --- |
| Reportaje «Así lucran con subsidios habitacionales» | CHV Noticias | 298.123 |
| Tutorial de postulación automática DS1 | MINVU | 183.007 |
| Tutorial de postulación en línea DS1 | MINVU | 88.566 |
| Ministro explica subsidio para viviendas de hasta 6 mil UF | TVN | 62.951 |
| «Genera 50 puntos al año» para DS1 | Francisco te ayuda | 43.523 |
| Cómo comprar con DS19 | Ni tan rubio | 35.762 |
| Guías de aplicación DS1 tramo 1 y 2 | Serviu RM | 28.241 y 27.964 |
| Factores de puntaje DS49 | Francisco te ayuda | 12.595 |

- Los videos sobre DS49 y comités tienen muchas menos vistas (cientos a 15 mil) que los de DS1. La audiencia en video es más de clase media que de comités [I].
- Canal de Déficit Cero: 1,21 mil suscriptores [V]. Suscriptores del canal del MINVU: no pude leerlos con certeza.
- TikTok: bloqueó la lectura. **Audiencias de TikTok sin confirmar.**

## 3. Asistentes con IA del Estado y marco

| Caso | Qué es | Evidencia |
| --- | --- | --- |
| Asistente Virtual MINVU | IA generativa sobre Copilot Studio, en prueba | [V] sección 1.1 |
| Aduana Responde | Asistente con IA en aduana.cl, 24/7, con encuesta al cierre. Sin cifras de uso | [V] [Aduanas, 16-11-2026](https://www.aduana.cl/aduanas-fortalece-sus-canales-de-atencion-con-un-nuevo-asistente-virtual/aduana/2026-11-16/103703.html) |
| RenCat (Renca) | Bot municipal; más de 21.000 conversaciones al mes en 2025 | [R] informe ACHM, parte interesada |
| Puerto Varas | IA por WhatsApp para denuncias ambientales; piloto hasta enero de 2027 | [R] |
| Línea 800 100 650 (Hacienda) | Responde una IA que pide el RUT | [R], sin confirmar si es piloto |
| ChileAtiende, SII | No hallé asistente con IA generativa | Búsqueda sin resultados; portada de ChileAtiende sin widget [V] |
| Chatbots municipales | Una tesis (U. de Valparaíso, diciembre de 2025) concluye que sirven poco como guías de trámite; solo dos municipios alcanzan nivel adecuado | [R] |

Marco:

- **Lineamientos de IA del sector público**: oficio 711/2023 del Ministerio de Ciencia; cuatro ejes (centrada en personas, transparencia y explicabilidad, privacidad, formación); cubre chatbots; pide informar a la ciudadanía que habla con una IA [R]. No confirmé una actualización en 2025 o 2026.
- **Compras**: Directiva de ChileCompra N.° 44/2026 para proyectos de ciencia de datos e IA [R].
- **Ley 21.180** de transformación digital: implementación gradual por grupos y fases, con término el 31-12-2027 tras la Ley 21.464 [R].
- **ClaveÚnica**: es la llave de la Ventanilla Única Social y de la postulación en línea [V, informe PNUD]. Un equipo externo no puede usarla en 24 horas. Todo lo que dependa del RUT de la persona queda fuera de la demo [I].
- **Interoperabilidad (PISEE)**: no investigada. La Ventanilla usa un modelo de «Sitio de Confianza» entre servicios [V, informe PNUD].
- **Datos personales**: rige la Ley 19.628. La Ley 21.719 se postergó al 15-10-2027 por la Ley 21.855, publicada el 23-11-2026 [R, Diario Constitucional y Cuatrecasas]. El RSH y la situación socioeconómica son datos sensibles: mejor no guardarlos [I].

## 4. Referentes internacionales

| Referente | Qué hace | Resultado medido | Marca |
| --- | --- | --- | --- |
| GOV.UK Chat (Reino Unido) | Asistente generativo sobre el contenido de GOV.UK | 10.136 usuarios y 23.838 preguntas en el piloto web. Exactitud de 76 % a 90 %. 73 % lo halló útil, 64 % satisfecho. 10,7 segundos por respuesta. 508 intentos de jailbreak bloqueados. Usuarios pidieron un asesor con acceso a sus datos personales, que no ofrece | [V] [GDS, 16-03-2026](https://insidegovuk.blog.gov.uk/2026/03/16/5-things-we-learned-testing-gov-uk-chat-an-ai-assistant-for-government), parte interesada |
| Nava Labs, Los Ángeles (EE. UU.) | Asistente RAG **para trabajadores sociales**, no para familias; cita fuentes | Ensayo aleatorio con 125 trabajadores: exactitud +40 %. Piloto real con 61: 65 % lo usó, uso decreciente, NPS 11 | [V] [Nava, 18-03-2026](https://www.navapbc.com/case-studies/evaluating-ai-assistive-chatbot-caseworkers). No cubre vivienda |
| Caddy (Citizens Advice, Reino Unido) | Copiloto para asesores, con revisión humana | 80 % de respuestas aprobadas sin cambios; asesores 1,5 veces más propensos a resolver | [R] |
| Turn2us (Reino Unido) | Calculadora de beneficios por reglas | 60 % de usuarios identificó beneficios nuevos en 2023 | [R], parte interesada |
| Propel (EE. UU., SNAP) | Asistente en app de beneficiarios | 53 % de adopción entre elegibles | [R], fuente secundaria |
| Infonavit (México) | Asistente por WhatsApp y web desde enero de 2025; menú de trámites y saldo | Sin cifras halladas | [R] |
| Mi Casa Ya (Colombia) | Consulta de estado de postulación en la web del ministerio | Postulaciones suspendidas en diciembre de 2024. El ministerio advierte que no pide datos por WhatsApp | [R] |
| Minha Casa Minha Vida (Brasil) | Asistentes privados por WhatsApp y voz (Morada.ai, MRV) que explican el programa para vender | Sin asistente oficial de Caixa hallado. Sin resultados medidos | [R] |
| Uruguay | — | No encontré nada | — |

Lecturas [I]:

- No hallé ninguna evaluación que mida más subsidios obtenidos gracias a un chatbot de vivienda.
- La mejor evidencia es de herramientas para el intermediario (trabajador social, asesor), con humano que revisa.
- La calculadora por reglas (Turn2us) es el formato con resultado más claro para la persona.
- El límite que encontró el Reino Unido es el mismo que vi en el MINVU: la gente quiere respuesta sobre su caso, no información general.

## 5. Tabla comparativa y huecos

| Producto | Usuario | Qué resuelve | Qué no | Evidencia de uso |
| --- | --- | --- | --- | --- |
| Asistente Virtual MINVU | Familias | Información general de programas y fechas | Estado del caso, oferta con cupos, cálculo, nómina de entidades | En prueba; sin cifras |
| Minga (Déficit Cero) | Familias registradas | Dudas de subsidios | No probado | 40 mil inscritos en la red en 2025 (parte interesada) |
| Minvu Conecta | MINVU, municipios, entidades | Registro de demanda | Vista ciudadana de su caso (prometida) | 2,5 millones de registros; 216 municipios |
| Ventanilla Única Social | Personas con ClaveÚnica | Lista de beneficios potenciales y estado de trámites | Vivienda casi no integrada; no explica | 8,77 millones de «usuarios» en 2025 |
| ChileAtiende | Todos | Fichas | Personalización | No medido aquí |
| Encuentra tu vivienda | Beneficiarios DS1 tramos 2 y 3 | Oferta nueva hasta 3.000 UF | DS49, usados | 683 subsidios aplicados desde julio de 2024 (parte interesada) |
| Inscripción DS19 | Beneficiarios con ClaveÚnica | Cupos por proyecto y SERVIU | Vista nacional | Sin cifras |
| subsidios.cl y portales | Compradores | Vitrina de proyectos | Elegibilidad neutral, DS49 | 5 mil ayudados en 2022 (parte interesada) |
| Casaverso y Vivi | Clientes BancoEstado | Simulación y preaprobación | Recomendación personalizada | Sin cifras de uso |
| YouTube y TikTok | Todos | Explicación en video | Verificación, caso propio | Hasta 298 mil vistas por video |

### Hueco 1. «¿En qué va lo mío?»: estado del comité, del proyecto y de la postulación

- Evidencia: el asistente del MINVU dice que no lo tiene [V]. Los dirigentes de 35 comunas lo piden. La Ficha Única Ciudadana lo promete y no está a la vista.
- Novedad defendible: **alta**. Nadie lo entrega hoy.
- Riesgo de «otro chatbot»: **bajo** si se muestra como ficha o línea de tiempo del proyecto con fuente y fecha.
- Riesgo real: **datos**. El estado por familia está tras ClaveÚnica. Solo es viable por proyecto, con datos públicos (conjuntos MINVU del repo, permisos, recepciones, actos del SERVIU). Si la demo usa datos inventados, el jurado lo nota.
- Riesgo político: el MINVU dirá que Minvu Conecta ya lo hará. Respuesta: 38 % de los municipios de la Región Metropolitana tienen acceso y la vista ciudadana no existe.

### Hueco 2. Ruta personal calculada: elegibilidad, ahorro, puntaje y camino realista

- Evidencia: el asistente del MINVU no calcula ahorro ni puntaje [V]. El MINVU admite que hay gente que postula al programa equivocado. La Ventanilla lista beneficios pero exige ClaveÚnica y no explica.
- Novedad defendible: **media**. Una calculadora por reglas no es nueva en el mundo, sí en Chile para vivienda, sin ClaveÚnica y con explicación.
- Riesgo de «otro chatbot»: **medio a alto**. Baja solo si el cálculo lo hace un motor de reglas explícito (decreto, artículo, llamado vigente) y el modelo de lenguaje solo conversa y explica. La demo debe mostrar el número, la regla citada y «qué te falta».
- Ventaja: se puede construir en 24 horas con documentos públicos y sin datos personales guardados.
- Riesgo: una regla mal codificada da una respuesta falsa con apariencia oficial. Hay que acotar a 2 o 3 programas.

### Hueco 3. Del subsidio a la llave: cruce neutral entre familias y oferta real

- Evidencia: el asistente del MINVU manda a «la sala de ventas» [V]. El MINVU reparte la oferta en ocho portales privados [V]. No hay vista nacional de cupos DS19 ni nómina consultable de entidades patrocinantes. 44.243 subsidios sin aplicar [R]. 105 mil viviendas sin vender en 2025 [V, MINVU, parte interesada].
- Novedad defendible: **alta ante este auspiciador**. Une subsidio sin usar con stock sin vender: le sirve a la familia y al socio de la CChC.
- Riesgo de «otro chatbot»: **bajo**. Es un buscador con mapa y verificación; la conversación es accesoria.
- Riesgo real: **datos de oferta**. Sin una fuente abierta de proyectos DS19 con cupos, queda en maqueta. Hay que confirmar qué trae el dato de conjuntos del repo y si los SERVIU publican llamados sin ingreso.
- Extra barato y vistoso: verificador contra estafas («¿esta entidad patrocinante está registrada?»), si la nómina es pública. **No confirmé que lo sea.**

### Variante transversal: herramienta para el intermediario

- Usuario: funcionaria de la oficina municipal de vivienda, dirigente de comité o asesor de entidad patrocinante.
- Por qué: es donde hay resultados medidos afuera (Nava, Caddy). El ministro Montes pidió que el acompañamiento sea «local, municipal y público» [V, cuadernillo]. Reduce el riesgo de respuesta errónea porque hay un humano que revisa.
- Contra: menos emotivo en una demo que «la señora que pregunta por su casa».

### Canal: voz y WhatsApp

- El asistente del MINVU es solo texto, en una página interior del sitio. El 70 % de las sesiones de la Ventanilla son desde el móvil [V]. El MINVU reconoce que muchos no tienen correo [V].
- La voz es un diferenciador de acceso real, pero no cambia el veredicto: voz sobre un RAG general sigue siendo «otro chatbot» [I].

## 6. La CChC y la vivienda social

- **Déficit Cero es del entorno CChC.** Nació en 2021 como iniciativa de TECHO-Chile y la CChC [R]. Su dirección es Av. Apoquindo 6750 y su canal de denuncias es el de «Cámara Chilena de la Construcción, sus corporaciones y fundaciones» [V, [deficitcero.cl](https://deficitcero.cl/)].
  - Consecuencia: el auspiciador ya tiene, vía su fundación, una plataforma de orientación con asistente virtual. Un clon compite con ellos. Un complemento (cálculo, oferta, estado) les sirve.
- **El gremio vive de los subsidios.** Su Gerencia de Vivienda y Urbanismo alertó que los subsidios caerían 15,9 % en 2026, a 161.233, y el DS49 cerca de 56 %; DS19 con 22.000 frente a un promedio de 27.000 [V, [DF, 11-02-2026](https://www.df.cl/empresas/construccion/existe-una-profunda-preocupacion-caida-en-la-entrega-de-los-principales), parte interesada].
- **Diagnóstico propio**: cerca de 980 mil viviendas requeridas; énfasis en clase media (Balance de Vivienda 2025) [citado del informe del equipo].
- **Propuesta reciente**: Cuenta de Ahorro Habitacional para el pie de la primera vivienda de hasta 4.000 UF. Datos que usa: propietarios de 63 % (2017) a 52 % (2024); los bancos financian 77 % del valor [V, [24 Horas, 26-08-2026](https://www.24horas.cl/actualidad/economia/cuenta-de-ahorro-habitacional-cchc-vivienda), parte interesada].
- **Hack 2026 CChC** (18 al 20-12-2026), Aceleradora Construir Innovando y Revi (IA para permisos): ya documentados en el informe del equipo. Muestran que la CChC valora IA aplicada a fricción de trámites, con cifras de adopción.
- **Calce** [I]:
  - Mejor calce: hueco 3. Acerca subsidios asignados a viviendas de socios. Habla el idioma del gremio: stock, ventas, ejecución de subsidios.
  - Buen calce: hueco 2 si incluye ahorro y pie, que es la bandera de la Cuenta de Ahorro Habitacional.
  - Calce delicado: hueco 1. Exponer atrasos de proyectos puede incomodar a constructoras y entidades patrocinantes. Contarlo como certeza y transparencia, no como fiscalización.
  - Evitar: presentar el producto como «el primer asistente de subsidios de Chile». Es falso y el jurado puede saberlo.

## Lo que no pude confirmar

- Fecha de lanzamiento, cobertura documental y cifras de uso del asistente del MINVU.
- Si el asistente telefónico 24/7 de Minvu Conecta opera.
- Cómo responde Minga (exige registro).
- La cifra de 44.243 subsidios sin aplicar (sitio bloqueado).
- Audiencias de TikTok.
- Herramientas digitales de TECHO, Fundación Vivienda y Urbanismo Social.
- Si existe fuente abierta de cupos DS19 y nómina pública de entidades patrocinantes.
- Quién es hoy el ministro: el cuadernillo de enero de 2026 lo firma Carlos Montes; prensa desde junio de 2026 nombra a Iván Poduje [R]. El informe previo del equipo pide no citar a Poduje como ministro. Verificar antes del pitch.
- Referentes de Uruguay; resultados medidos de Infonavit, Colombia y Brasil.

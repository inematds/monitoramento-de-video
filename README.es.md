# Cámara que Avisa: monitoreo de video por reglas

[![Cámara que Avisa](guia/assets/banner-es.jpg)](https://inematds.github.io/monitoramento-de-video/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## 📖 Guía de uso

Guía completa (página de inicio y pasos): **https://inematds.github.io/monitoramento-de-video/guia/es/**

## Qué es

Tu cámara graba todo y no te avisa de nada. Este kit hace que te avise: marcas en la imagen la zona que te interesa y escribes la regla (algo cruzó la línea, hay movimiento en el área, alguien se quedó quieto, el tanque se llenó, la cámara quedó tapada). Sirve para tiendas, talleres, fincas, garajes y depósitos. Funciona en tu computadora con un video, una cámara web o una cámara IP, sin un modelo de IA. Necesitas Python y una cámara o una grabación.

La idea surgió al ver los 135 videos cortos del canal [OpenViewer](https://www.tiktok.com/@openviewer), que muestra un caso de visión por computadora al día. El [catálogo](CATALOGO.md) clasifica las ideas según lo que requiere cada una: cuáles se pueden empezar con una regla simple, cuáles requieren un detector de objetos y cuáles necesitan un modelo especializado. Es el método «IA en el lugar correcto»: primero una regla simple y, solo cuando reconocer algo hace la diferencia, IA. Este kit es independiente de OpenViewer y no utiliza su código.

## Empieza por pedírselo a tu IA

```
Descarga https://github.com/inematds/monitoramento-de-video, ejecuta la escena de demostración y muéstrame el informe. Antes de instalar nada, dime qué vas a instalar y espera a que te dé el visto bueno. Después extrae un fotograma de mi video, ayúdame a marcar las zonas y escribe mi archivo regras.yaml.
```

## Las reglas

| tipo | avisa cuando | campos |
|---|---|---|
| `linha` | algo cruza la línea | `pontos`, `so_sentido` (opcional) |
| `movimento` | hay movimiento en el área | `zona`, `fracao` |
| `permanencia` | alguien o algo permanece en el área | `zona`, `segundos` |
| `nivel` | el líquido o el material supera la marca | `zona`, `limite`, `hsv_min`/`hsv_max` o `escuro_ate` |
| `cor` | aparece un color en el área | `zona`, `hsv_min`, `hsv_max` |
| `tampada` | la imagen se oscurece o alguien tapa o gira la cámara | `segundos` |

## Cuánto cuesta

La guía y el kit son gratis, y vigilar el video no tiene cobro por uso. Necesitas una computadora y una cámara o una grabación. Claude Code o Codex, que te ayuda a instalar y a marcar las zonas, se paga por separado, con suscripción: consulta el precio en el sitio oficial.

- **🧠 IA:** Instala el kit con tu permiso, te ayuda a marcar las zonas en la imagen y escribe el archivo de reglas. Solo esa conversación consume el límite de tu plan.
- **⚙️ Programa, sin IA:** Mira el video, lo compara con el lugar sin movimiento, aplica las reglas, escribe los avisos y arma el informe. Se ejecuta en tu computadora, sin gastar IA.

## Qué incluye el kit

Este kit te ayuda a hacer que tu cámara te avise cuando algo cambia en el punto de la imagen que marcaste, sin que tengas que volver a ver toda la grabación. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Programa que mira el video](vigia.py)**: compara cada imagen con la escena inicial, o con una foto del lugar vacío, y escribe un aviso cuando se cumple una regla.
- **[Seis tipos de regla](vigia.py)**: avisa de línea cruzada, movimiento, algo quieto en el área, nivel, color marcado y cámara tapada.
- **[Imagen con cuadrícula](vigia.py)**: toma una foto de tu video y dibuja una cuadrícula numerada, que ayuda a marcar el área de cada regla.
- **[Plantilla de reglas](regras.exemplo.yaml)**: trae cuatro reglas ya completas (línea, movimiento, algo quieto y cámara tapada) que ajustas a tu imagen.
- **[Informe de los avisos](vigia.py)**: enumera, cuando el programa termina, el segundo del video, la regla y lo que pasó; también se genera como hoja de cálculo.
- **[Video marcado](vigia.py)**: graba, si lo pides, una copia del video con las áreas, las líneas y lo que cambió dibujados encima.
- **[Conexión con otro programa](vigia.py)**: llama a un programa tuyo en cada aviso y le pasa la regla, el motivo y el segundo; el envío al celular corre por tu cuenta.

**Lo que viene incluido**

- **[Escena de demostración](demo.py)**: crea un video inventado de 12 segundos, ya con cinco reglas, y te deja probar sin cámara.
- **[Catálogo de 135 ideas (en portugués)](CATALOGO.md)**: separa ideas de cámara inteligente según el título: las que puedes empezar aquí y las que requieren IA de reconocimiento.
- **[Generador del catálogo](catalogo.py)**: rehace el catálogo a partir de una lista de videos en texto, que ya viene incluida y puedes actualizar.
- **[Manual para construir desde cero (en portugués)](PLAYBOOK.md)**: muestra cómo armar el programa desde la carpeta vacía, con pedidos para copiar en la IA y pruebas en varias etapas.
- **[Pruebas automáticas](tests/test_vigia.py)**: verifican cinco de las seis reglas en la escena inventada y el rechazo de una regla mal escrita; la regla de color queda sin prueba.

## El proceso, de principio a fin

1. ⚙️ Descarga el kit: `git clone https://github.com/inematds/monitoramento-de-video && cd monitoramento-de-video`
2. ⚙️ Instala las dependencias en un entorno aislado: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`. Solo se probó en Linux. En Windows, el equivalente sería usar `py` en lugar de `python3` (sin probar).
3. ⚙️ Prueba el kit sin cámara: `python3 demo.py && python3 vigia.py rodar --video demo/cena.mp4 --regras demo/regras.yaml --marcado`
4. 🧠 Extrae un fotograma de tu cámara: `python3 vigia.py quadro --video meu.mp4 --saida quadro.jpg`
5. 🧠 Copia `regras.exemplo.yaml` a `regras.yaml` y ajusta las zonas con la cuadrícula del fotograma.
6. ⚙️ Haz una prueba con una grabación: `python3 vigia.py rodar --video meu.mp4 --regras regras.yaml --marcado`
7. 🧠 Revisa `saida/relatorio.html` y `saida/marcado.mp4` y ajusta `limiar`, `area_min` y los segundos.
8. ⚙️ Conecta el monitor a tu cámara: `python3 vigia.py rodar --video "rtsp://…" --regras regras.yaml --ao-avisar "seu-comando"`
9. ⚙️ Actualiza el catálogo de ideas: `python3 catalogo.py catalogo/canal.txt`

## Límites

- Detecta cambios en la imagen sin reconocer qué los provocó. Una sombra intensa, la lluvia y los cambios de iluminación pueden activar alertas.
- La comparación se hace con un fotograma de fondo fijo (el primero o el archivo indicado en `fundo:`). Si cambia la escena, cambia el fondo.
- No identifica a nadie. Avisa a las personas que grabes y cumple con la LGPD. Una cámara no sustituye la supervisión de niños ni la atención de emergencias.
- El catálogo clasifica cada video por su título, sin poner a prueba lo que muestra el canal.
- Se hicieron 8 pruebas con video sintético (`tests/`). Cubren las reglas de línea, movimiento, permanencia, nivel y cámara tapada en la escena de demostración, además del rechazo de una regla mal escrita y el cálculo del cruce. La regla de color no tiene una prueba propia. Si usas una cámara real, ajusta las zonas y los umbrales.

Para construirlo desde cero, consulta [PLAYBOOK.md](PLAYBOOK.md).

Proyectos relacionados: [monitoramento-humano](https://github.com/inematds/monitoramento-humano) (conteo de personas y mapa de calor),
[monitor-de-obra](https://github.com/inematds/monitor-de-obra), [vigia-de-loja](https://github.com/inematds/vigia-de-loja).

## Instalación técnica

Python 3.10+, `opencv-python-headless`, `numpy`, `pyyaml`. Ejecuta las pruebas con `python3 -m unittest tests.test_vigia`.

| archivo | función |
|---|---|
| `vigia.py` | ejecuta las reglas y genera el informe |
| `demo.py` | genera la escena de demostración |
| `catalogo.py` | genera `CATALOGO.md` |
| `regras.exemplo.yaml` | sirve de punto de partida para tus reglas |

Licencia MIT. INEMA.CLUB: https://inema.club
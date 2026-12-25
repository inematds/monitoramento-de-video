# Camera That Alerts: Rule-Based Video Monitoring

[![Camera That Alerts](guia/assets/banner-en.jpg)](https://inematds.github.io/monitoramento-de-video/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## 📖 User Guide

The full guide includes an overview and step-by-step instructions at **https://inematds.github.io/monitoramento-de-video/guia/en/**

## What it is

Your camera records everything and never tells you when something happens. This kit lets you mark the parts of the frame that matter and write rules for when to get an alert. Something crosses a line, there’s motion in an area, someone stays in one place, a tank fills up, or the camera gets covered. You can use it in a store, workshop, small farm, garage, or warehouse. It runs on your computer with a recording, a webcam, or an IP camera and requires no AI model. You’ll need Python and a camera or recording.

The idea came from watching 135 short videos from [OpenViewer](https://www.tiktok.com/@openviewer), a channel that shares one computer vision use case a day. The [catalog](CATALOGO.md) groups ideas by what they need. Some can start with a simple rule, while others need an object detector or a specialized model. That’s the “AI in the right place” approach. Start with simple rules and use AI only where recognition makes a difference. This is an independent kit that uses no OpenViewer code.

## Get Started by Asking Your AI

```
Download https://github.com/inematds/monitoramento-de-video, run the demo scene, and show me the report. Before installing anything, tell me what you plan to install and wait for my approval. Then extract a frame from my video, help me mark the zones, and write my regras.yaml file.
```

## The Rules

| Type | Triggers an alert when | Fields |
|---|---|---|
| `linha` | something crosses the line | `pontos`, `so_sentido` (optional) |
| `movimento` | there’s motion in the area | `zona`, `fracao` |
| `permanencia` | someone or something stays in the area | `zona`, `segundos` |
| `nivel` | the liquid or material rises above the mark | `zona`, `limite`, `hsv_min`/`hsv_max` or `escuro_ate` |
| `cor` | a color appears in the area | `zona`, `hsv_min`, `hsv_max` |
| `tampada` | the camera image goes dark, or the camera is covered or turned away | `segundos` |

## How much it costs

The guide and the kit are free, and there's no usage charge for watching the video. You need a computer and a camera or a recording. Claude Code or Codex, which helps you install the kit and mark the areas, is paid separately by subscription: check the price on the official website.

- **🧠 AI:** Installs the kit with your OK, helps you mark the areas on the image, and writes the rules file. Only this conversation counts against your plan's limit.
- **⚙️ Software, no AI:** Watches the video, compares it with what the scene looks like when nothing is moving, applies the rules, writes the alerts, and builds the report. It runs on your computer without using any AI.

## What’s in the kit

This kit helps you get an alert from your camera when something changes in the part of the image you marked, so you don't have to rewatch the entire recording. Here’s what you get:

**The main pieces**

- **[Program that watches the video](vigia.py)**: compares each image with the initial scene, or with a photo of the empty spot, and writes an alert when a rule is met.
- **[Six types of rules](vigia.py)**: alerts you to a line crossing, motion, something staying put in the area, level, a marked color, and a covered camera.
- **[Image with a grid](vigia.py)**: captures a still image from your video and overlays a numbered grid, which helps you mark the area for each rule.
- **[Rules template](regras.exemplo.yaml)**: comes with four rules filled in (line, motion, staying put, and covered camera) that you adjust to your image.
- **[Alert report](vigia.py)**: lists, when the program finishes, the second of the video, the rule, and what happened; it also comes as a spreadsheet.
- **[Marked-up video](vigia.py)**: saves, if you ask for it, a copy of the video with the areas, the lines, and what changed drawn on top.
- **[Connection to another program](vigia.py)**: calls a program of yours on each alert and passes along the rule, the reason, and the second; sending it to your phone is up to you.

**What's included**

- **[Demo scene](demo.py)**: creates a made-up 12-second video, already set up with five rules, and lets you try things out without a camera.
- **[Catalog of 135 ideas (in Portuguese)](CATALOGO.md)**: sorts smart camera ideas by title: the ones you can start on here and the ones that need recognition AI.
- **[Catalog generator](catalogo.py)**: rebuilds the catalog from a text list of videos, which is included and which you can update.
- **[Guide to building it from scratch (in Portuguese)](PLAYBOOK.md)**: shows how to build the program starting from an empty folder, with prompts to copy into the AI and tests at several stages.
- **[Automated tests](tests/test_vigia.py)**: check five of the six rules on the made-up scene and the rejection of a badly written rule; the color rule has no test.

## The Process, from Start to Finish

1. ⚙️ Download the kit with `git clone https://github.com/inematds/monitoramento-de-video && cd monitoramento-de-video`
2. ⚙️ Install in an isolated environment with `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`. Tested on Linux only. On Windows, the equivalent would use `py` in place of `python3` (untested).
3. ⚙️ Try it without a camera using `python3 demo.py && python3 vigia.py rodar --video demo/cena.mp4 --regras demo/regras.yaml --marcado`
4. 🧠 Capture a frame from your camera with `python3 vigia.py quadro --video meu.mp4 --saida quadro.jpg`
5. 🧠 Copy `regras.exemplo.yaml` to `regras.yaml` and adjust the zones using the grid on the frame
6. ⚙️ Test it on a recording with `python3 vigia.py rodar --video meu.mp4 --regras regras.yaml --marcado`
7. 🧠 Review `saida/relatorio.html` and `saida/marcado.mp4`, then adjust `limiar`, `area_min`, and the timing values in seconds
8. ⚙️ Connect to the camera with `python3 vigia.py rodar --video "rtsp://…" --regras regras.yaml --ao-avisar "seu-comando"`
9. ⚙️ Update the idea catalog with `python3 catalogo.py catalogo/canal.txt`

## Limitations

- The kit detects changes in the image without identifying what changed. Strong shadows, rain, and changes in lighting can trigger alerts.
- The kit compares the image with a fixed background frame. It uses the first frame or the file specified in `fundo:`. If the scene changes, replace the background.
- The kit does not identify anyone. Notify people who are being recorded and follow Brazil’s General Data Protection Law (LGPD). A camera cannot replace child supervision or emergency response.
- The catalog groups videos by title. The examples shown in the videos were not tested.
- The eight tests in `tests/` use synthetic footage. They cover line crossing, motion, presence over time, level, and camera obstruction in the demo scene, as well as rejection of an invalid rule and the line-crossing calculation. The color rule has no dedicated test. A real camera requires adjustments to the zones and thresholds.

To build it from scratch, see [PLAYBOOK.md](PLAYBOOK.md).

Related projects include [monitoramento-humano](https://github.com/inematds/monitoramento-humano) (people counting and heat maps), [monitor-de-obra](https://github.com/inematds/monitor-de-obra), and [vigia-de-loja](https://github.com/inematds/vigia-de-loja).

## Technical Setup

Requires Python 3.10+, `opencv-python-headless`, `numpy`, and `pyyaml`. Run the tests with `python3 -m unittest tests.test_vigia`.

| File | Purpose |
|---|---|
| `vigia.py` | Runs the rule engine and generates the report |
| `demo.py` | Generates the demo scene |
| `catalogo.py` | Generates `CATALOGO.md` |
| `regras.exemplo.yaml` | Provides a starting point for your rules |

MIT License. [INEMA.CLUB](https://inema.club)
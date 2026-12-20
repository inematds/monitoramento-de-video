# Playbook: da pasta vazia à câmera que avisa

Objetivo: um programa que lê vídeo, aplica regras marcadas no quadro e registra avisos.

```
vídeo/webcam/RTSP → reduzir a 640 px → diferença para o fundo → manchas → rastreio anônimo → regras → avisos + relatório
```

## 0. Pastas

```
camera-que-avisa/
├── vigia.py             motor
├── demo.py              cena de teste
├── regras.yaml          suas zonas
├── tests/test_vigia.py
└── saida/               relatorio.html, eventos.csv, resumo.json, marcado.mp4
```

```bash
mkdir camera-que-avisa && cd camera-que-avisa && git init
python3 -m venv .venv && . .venv/bin/activate && pip install opencv-python-headless numpy pyyaml
```

## 1. A cena de teste vem primeiro

Peça: "Crie demo.py que gera um vídeo de 12 s com: um bloco cruzando uma linha, outro que entra numa área e fica
parado, um tanque que enche e a tela preta no fim. Grave também o regras.yaml correspondente."

Teste: `python3 demo.py` cria `demo/cena.mp4`. Abra e confira os quatro acontecimentos.

## 2. Ler o vídeo e achar o que mudou

Peça: "Crie vigia.py: abre vídeo, webcam ou RTSP com OpenCV, reduz para 640 px, compara cada quadro com o fundo
(absdiff, limiar, abertura e dilatação) e devolve as caixas maiores que area_min."

Teste: com `--marcado`, as caixas acompanham os blocos.

## 3. Rastreio anônimo

Peça: "Ligue cada mancha à mais próxima do quadro anterior, com número anônimo e tolerância a sumiço curto."

## 4. Uma regra de cada vez

Para cada tipo (`linha`, `movimento`, `permanencia`, `nivel`, `cor`, `tampada`), peça: "Acrescente a regra X no
regras.yaml, recuse campo faltando com mensagem clara e escreva o teste que prova quando avisa e quando não avisa."

Teste: `python3 -m unittest tests.test_vigia`.

## 5. Aviso e relatório

Peça: "Grave eventos.csv, resumo.json e relatorio.html; aceite --ao-avisar com um comando que recebe VIGIA_REGRA,
VIGIA_DETALHE e VIGIA_TEMPO."

Exemplo de comando: `--ao-avisar "notify-send vigia"` (Linux) ou o seu próprio script de mensagem.

## 6. Na câmera de verdade

1. `python3 vigia.py quadro --video "rtsp://usuario:senha@ip/stream" --saida quadro.jpg`
2. Marque as zonas pela grade.
3. Grave 10 minutos e rode com `--marcado`. Ajuste `limiar` e `area_min` até parar o alarme falso.
4. Deixe ligado com `systemd`:

```ini
# ~/.config/systemd/user/vigia.service
[Service]
WorkingDirectory=%h/camera-que-avisa
ExecStart=%h/camera-que-avisa/.venv/bin/python vigia.py rodar --video "rtsp://…" --regras regras.yaml
Restart=always
[Install]
WantedBy=default.target
```

`systemctl --user enable --now vigia`

Nota: a versão atual guarda os avisos em memória e grava o relatório quando encerra. Para uso contínuo, use
`--ao-avisar` (dispara na hora) e rode em blocos com `--segundos 3600`.

## 7. Quando a regra não basta

Se precisa saber **o que** é (pessoa, carro, navio), aí entra um detector de objetos; placa, rosto, queda ou fumaça
pedem modelo especializado. Veja o `CATALOGO.md` e decida com o custo na mão.

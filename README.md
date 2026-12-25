# Câmera que Avisa: monitoramento de vídeo por regras

[![Câmera que Avisa](guia/assets/banner.jpg)](https://inematds.github.io/monitoramento-de-video/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## 📖 Guia de uso

Guia completo (landing + passo a passo): **https://inematds.github.io/monitoramento-de-video/guia/**

## O que é

Sua câmera grava tudo e não te avisa de nada. Este kit faz ela avisar: você marca no quadro onde importa e escreve a
regra (cruzou a linha, tem movimento na área, alguém ficou parado, o tanque encheu, a câmera foi tapada). Serve para
loja, oficina, sítio, garagem, depósito. Roda no seu computador com um vídeo, a webcam ou uma câmera IP, sem modelo de
IA. Precisa de Python e de uma câmera ou gravação.

A ideia veio de olhar os 135 vídeos curtos do canal [OpenViewer](https://www.tiktok.com/@openviewer), que mostra um
caso de visão computacional por dia. O [catálogo](CATALOGO.md) separa o que cada ideia pede: o que dá para começar com
regra simples, o que precisa de um detector de objetos e o que precisa de modelo especializado. É o método "IA no lugar
certo": regra simples primeiro, IA só onde reconhecer faz diferença. Este kit não é do OpenViewer nem usa o código dele.

## Começar pedindo à sua IA

```
Baixe https://github.com/inematds/monitoramento-de-video, rode a cena de demonstração e mostre o relatório. Antes de instalar qualquer coisa, me diga o que vai instalar e espere o meu sim. Depois tire um quadro do meu vídeo, me ajude a marcar as zonas e escreva o meu regras.yaml.
```

## As regras

| tipo | avisa quando | campos |
|---|---|---|
| `linha` | algo cruza a linha | `pontos`, `so_sentido` (opcional) |
| `movimento` | há movimento na área | `zona`, `fracao` |
| `permanencia` | alguém ou algo fica na área | `zona`, `segundos` |
| `nivel` | o líquido ou material passa da marca | `zona`, `limite`, `hsv_min`/`hsv_max` ou `escuro_ate` |
| `cor` | uma cor aparece na área | `zona`, `hsv_min`, `hsv_max` |
| `tampada` | a câmera escurece, é coberta ou virada | `segundos` |

## Quanto custa

O guia e o kit são grátis, e vigiar o vídeo não tem cobrança por uso. Você precisa ter um computador e uma câmera ou gravação. O Claude Code ou o Codex, que ajuda a instalar e marcar as áreas, é pago à parte, por assinatura: confira o preço no site oficial.

- **🧠 IA:** Instala o kit com o seu sim, ajuda a marcar as áreas na imagem e escreve o arquivo de regras. Só essa conversa gasta o limite do plano.
- **⚙️ Programa, sem IA:** Olha o vídeo, compara com o lugar parado, aplica as regras, escreve os avisos e monta o relatório. Roda no seu computador, sem gastar IA.

## O que vem no kit

Este kit serve para fazer a sua câmera avisar quando algo muda no ponto da imagem que você marcou, sem você ter de rever a gravação inteira. Para isso, você recebe:

**As peças principais**

- **[Programa que olha o vídeo](vigia.py)**: compara cada imagem com a cena inicial, ou com uma foto do lugar vazio, e escreve um aviso quando uma regra é atendida.
- **[Seis tipos de regra](vigia.py)**: avisa de linha cruzada, movimento, algo parado na área, nível, cor marcada e câmera tapada.
- **[Imagem com grade](vigia.py)**: tira uma foto do seu vídeo e desenha uma grade numerada, que ajuda a marcar a área de cada regra.
- **[Modelo de regras](regras.exemplo.yaml)**: traz quatro regras preenchidas (linha, movimento, algo parado e câmera tapada) que você ajusta à sua imagem.
- **[Relatório dos avisos](vigia.py)**: lista, quando o programa termina, o segundo do vídeo, a regra e o que houve; também sai em planilha.
- **[Vídeo marcado](vigia.py)**: grava, se você pedir, uma cópia do vídeo com as áreas, as linhas e o que mudou desenhados por cima.
- **[Ligação com outro programa](vigia.py)**: chama um programa seu a cada aviso e passa a regra, o motivo e o segundo; o envio ao celular fica por sua conta.

**O que vem junto**

- **[Cena de demonstração](demo.py)**: cria um vídeo inventado de 12 segundos, já com cinco regras, e deixa você experimentar sem câmera.
- **[Catálogo de 135 ideias](CATALOGO.md)**: separa ideias de câmera inteligente pelo título: as que dão para começar aqui e as que pedem IA de reconhecimento.
- **[Gerador do catálogo](catalogo.py)**: refaz o catálogo a partir de uma lista de vídeos em texto, que já vem junto e você pode atualizar.
- **[Manual para construir do zero](PLAYBOOK.md)**: mostra como montar o programa desde a pasta vazia, com pedidos para copiar na IA e testes em várias etapas.
- **[Testes automáticos](tests/test_vigia.py)**: confere cinco das seis regras na cena inventada e a recusa de regra mal escrita; a regra de cor fica sem teste.

## O processo, do início ao fim

1. ⚙️ Baixar o kit: `git clone https://github.com/inematds/monitoramento-de-video && cd monitoramento-de-video`
2. ⚙️ Instalar num ambiente isolado: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`. Testado só em Linux; no Windows o equivalente seria `py` no lugar de `python3` (não testado).
3. ⚙️ Experimentar sem câmera: `python3 demo.py && python3 vigia.py rodar --video demo/cena.mp4 --regras demo/regras.yaml --marcado`
4. 🧠 Tirar um quadro da sua câmera: `python3 vigia.py quadro --video meu.mp4 --saida quadro.jpg`
5. 🧠 Copiar `regras.exemplo.yaml` para `regras.yaml` e ajustar as zonas pela grade do quadro
6. ⚙️ Testar numa gravação: `python3 vigia.py rodar --video meu.mp4 --regras regras.yaml --marcado`
7. 🧠 Conferir `saida/relatorio.html` e `saida/marcado.mp4`; ajustar `limiar`, `area_min` e os segundos
8. ⚙️ Ligar na câmera: `python3 vigia.py rodar --video "rtsp://…" --regras regras.yaml --ao-avisar "seu-comando"`
9. ⚙️ Atualizar o catálogo de ideias: `python3 catalogo.py catalogo/canal.txt`

## Limites

- Não reconhece o que é a coisa: vê que algo mudou na imagem. Sombra forte, chuva e troca de luz podem disparar.
- A comparação é com um quadro de fundo fixo (o primeiro, ou o arquivo em `fundo:`). Se a cena muda, troque o fundo.
- Não identifica ninguém. Avise quem é filmado e siga a LGPD; câmera não substitui cuidado com criança ou emergência.
- O catálogo é separado pelo título de cada vídeo, sem testar o que o canal mostra.
- Testado em vídeo sintético (`tests/`): 8 testes, que cobrem as regras de linha, movimento, permanência, nível e câmera tapada na cena de demonstração, a recusa de regra mal escrita e o cálculo do cruzamento. A regra de cor não tem teste próprio. Câmera real pede ajuste das zonas e dos limiares.

Construir do zero: [PLAYBOOK.md](PLAYBOOK.md).

Parentes: [monitoramento-humano](https://github.com/inematds/monitoramento-humano) (conta pessoas e mapa de calor),
[monitor-de-obra](https://github.com/inematds/monitor-de-obra), [vigia-de-loja](https://github.com/inematds/vigia-de-loja).

## Instalação técnica

Python 3.10+, `opencv-python-headless`, `numpy`, `pyyaml`. Testes: `python3 -m unittest tests.test_vigia`.

| arquivo | o quê |
|---|---|
| `vigia.py` | o motor das regras e o relatório |
| `demo.py` | gera a cena de demonstração |
| `catalogo.py` | gera o `CATALOGO.md` |
| `regras.exemplo.yaml` | ponto de partida das suas regras |

Licença MIT. INEMA.CLUB: https://inema.club

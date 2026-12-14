# Ovos do Ninho: Entregas 🥚🚗

Jogo 3D de direção no navegador, inspirado na granja **Ovos do Ninho** (Araraquara-SP, 2020–2021).
Você dirige uma **Perua 94 verde** levando ovos caipiras da granja até os varejões da cidade,
sem quebrar a carga em buracos, lombadas, paralelepípedo e curvas fechadas.

**Jogar:** https://ovos-do-ninho.netlify.app

![Menu](docs/menu.jpg)

| Turno do dia em Araraquara | Noite dos Zumbis |
|---|---|
| ![Cidade de dia](docs/cidade-dia.jpg) | ![Noite dos zumbis](docs/noite-zumbis.jpg) |

![Carros](docs/carros.jpg)

## Stack

![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Three.js](https://img.shields.io/badge/Three.js-000000?logo=threedotjs&logoColor=white)
![WebGL](https://img.shields.io/badge/WebGL-990000?logo=webgl&logoColor=white)
![Netlify](https://img.shields.io/badge/Netlify-00C7B7?logo=netlify&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?logo=playwright&logoColor=white)

| Camada | Tecnologia | Uso no projeto |
|---|---|---|
| Linguagens | HTML5, CSS3, JavaScript (ES2020, vanilla) | Tudo em um único `index.html`, sem build e sem dependências locais |
| Gráficos 3D | **Three.js r128 (WebGL)** | Cena, sombras, faróis (SpotLight), reflexos (PMREM), `InstancedMesh` para milhares de árvores, casas e janelas, `Raycaster` para a mira |
| Texturas | Canvas 2D API | Asfalto, paralelepípedo, terra, canavial, rótulos, placas e minimapa gerados por código |
| Áudio | Web Audio API | Buzina, trovão, gemidos e gritos dos zumbis e canhão sintetizados em tempo real, sem arquivos de som |
| Gameplay | Física e IA próprias | Modelo de veículo arcade, colisões AABB/círculo, trânsito em grade com semáforos, pedestres, ondas de zumbis |
| Persistência | `localStorage` + código Base64 | Save automático (nível, caixa, melhorias, gasolina) e exportação do progresso entre aparelhos |
| Interface | CSS responsivo, Pointer Events, Google Fonts | HUD adaptado a PC e celular, controles por toque, DM Serif Display + Rubik |
| Deploy | Netlify | Hospedagem estática |
| Qualidade | Playwright + Chromium headless | Capturas automatizadas para validar layout e cenas durante o desenvolvimento |

## Funcionalidades

- **Entregas com carga frágil:** buracos, lombadas, costela de vaca, curvas e batidas quebram ovos; o pagamento é por dúzia inteira e no prazo.
- **Mapa único com progressão:** Araraquara desde o início; o **Assentamento Bela Vista** (vila rural com ruas de terra) no nível 3; a estrada para **Américo Brasiliense** abre no nível 5 e para **São Carlos** no nível 10.
- **Garagem:** pintura, capacidade, suspensão reforçada, tanque de gasolina, motor **1.8 envenenado** e **1.8 Turbo**, nitro, o **Jipinho 4x4** e a **Picape 4x4** cabine dupla com motor 3.0 Turbo Diesel opcional (nível 10) e o **Furgão** (nível 15).
- **Gasolina e postos:** consumo por distância e carga, postos em cada cidade e guincho em caso de pane seca.
- **Ração das galinhas:** cada 300 ovos entregues gastam 100 kg; sem ração não há carga na granja (compra automática de 100 kg se houver caixa, ou na garagem).
- **Cidade viva:** semáforos, radar, placas, carros andando, pedestres, estacionamentos a 45° nas laterais, o mercado **Atacadinho** (também recebe entregas) e uma indústria de suco de laranja.
- **Noite com chuva:** faróis, relâmpagos com trovão e zumbis atravessando a rua.
- **Noite dos Zumbis (nível 8):** ondas de zumbis em Araraquara e um canhão de ovos no teto da Perua, com mira pelo mouse.

## Controles

| Ação | Teclado / mouse | Celular |
|---|---|---|
| Dirigir | `W A S D` ou setas | ◀ ▶ Acelera / Freio |
| Freio de mão | `Espaço` | — |
| Farol / buzina | `L` / `H` | Farol / Bi-bi |
| Câmera / gráficos | `C` / `G` | — |
| Atirar ovo (zumbis) | Mouse mira + clique, ou `F` | Ovo |
| Nitro | `Shift` | Nitro |

## Rodar localmente

Basta abrir o `index.html` no navegador (precisa de internet para carregar o Three.js e as fontes).
Ou sirva a pasta: `npx serve .`

## Créditos

Ideia, direção e testes: **Samuel Konig (Trento)**.
Desenvolvido com o **Claude (Anthropic)** como par de programação.

## English edition

An English build lives in [`en/index.html`](en/index.html). It is generated from the Portuguese source with `python3 tools/build_en.py index.html en/index.html`.

## Vídeo

[Noite dos Zumbis em ação (37 s)](docs/noite-dos-zumbis.mp4) — gravado quadro a quadro com `tools/video/film_zumbis.py` (Playwright + ffmpeg).

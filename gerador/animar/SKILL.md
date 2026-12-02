---
name: rs-video-animado
description: Gera vídeo animado (gráficos, voz clonada de RSS, legenda, trilha) para Reel/Short ou YouTube/LinkedIn. Use só quando RSS disser "animar", "animar horizontal" ou "animar tudo".
---

# Vídeo animado de RSS

Transforma um conteúdo já aprovado em pauta (dado, estudo, passo a passo) num vídeo com gráficos que se constroem, narração na voz clonada de Robson Santos da Silva, legenda que acompanha cada palavra, trilha e efeito sonoro. Não usa fotos nem rosto.

## Quando usar

Somente quando RSS pedir de forma explícita com um destes comandos. Sem o comando, não use esta skill e não gaste créditos.

| Comando | Gera | Destino |
|---|---|---|
| `animar` | Vertical 1080x1920, 30 a 40 s | Reel do Instagram e Short do YouTube |
| `animar horizontal` | Horizontal 1920x1080, 3 a 5 min | Vídeo normal do YouTube e LinkedIn |
| `animar tudo` | Vertical e horizontal com a MESMA narração curta (30 a 40 s) | Reel, Short e LinkedIn |

Para o Short, gere a versão com a tela final trocada para "Vídeo completo no canal" (só muda o campo `sobretitulo`/`perfil` da cena `cta`; renderize de novo sem nova narração).

## Passo 1. Roteiro da narração

- Vertical: 80 a 95 palavras. Horizontal longo: 450 a 700 palavras.
- O número principal entra na PRIMEIRA frase (ajuste de pauta de 29/11/2026).
- Números escritos por extenso ("vinte e dois por cento"). Toda frase traz dado, fonte, instituição, período ou mecanismo.
- Use só números conferidos na fonte primária. Nada inventado.
- Passe o roteiro pela skill `anthropic-skills:humanizer` antes de gerar a voz. Sem travessões, sem "não é X, é Y", sem fechamento motivacional.
- A voz é a do próprio RSS (clonada). Não ponha na boca dele opiniões ou experiências que ele não declarou.
- Encerramento padrão: "Siga o perfil para acompanhar outros dados como este."

## Passo 2. Voz e tempos por palavra (ElevenLabs)

1. `creative_create_flow` (um fluxo por vídeo).
2. `creative_generate_speech` com `voice_id` `6zt1FLx8MqvrJx3SU1kz` (cigrobson, voz clonada), `model_id` `eleven_multilingual_v2`, `generations_count` 1, `flow_id` do passo 1. Não repita a chamada para "tentar de novo": cada chamada cobra.
3. Quando terminar (uma consulta a `creative_get_flow_run_status`), baixe o `content_url` com curl para `voz.mp3`.
4. `creative_transcribe_audio` com `connect_from` = nó da fala, `model_id` `eleven_scribe_v1`. Baixe `words_download_url` para `words.json`.
5. Se a fala vertical passar de 40 s, use `--tempo` até 1.12 no render (acelera sem mudar o tom).

## Passo 3. Roteiro de cenas (JSON)

Uma cena por ideia. Cada cena começa na palavra indicada em `inicio` (trecho do texto narrado, começo da frase). `quando` marca a palavra em que o gráfico revela o número. Modelo completo: `gerador/animar/exemplo_nature.json`.

Campos gerais: `pilar` (`dado`, `organizacoes`, `tendencias`, `atalho`; define a cor de destaque), `fonte_curta` (cabeçalho, ex. "Nature · jan. 2026"), `cenas`.

| tipo | Para que serve | Campos |
|---|---|---|
| `barras` | Comparar grupos (ex. 3× e 5×) | `titulo`, `base_rotulo`, `alvo_rotulo`, `itens[{valor, sufixo, exibir, rotulo, quando}]` |
| `contador` | Número grande que sobe + matriz de pontos | `selo`, `valor`, `casas`, `sufixo`, `legenda`, `quando`, `pontos`, `chips`, `chips_quando` |
| `frase` | Virada do raciocínio | `sobretitulo`, `texto` (aceita `<br>`) |
| `circulo` | Redução ou aumento de um conjunto (%) | `valor` (negativo = redução), `legenda`, `rotulo_fora`, `rotulo_dentro`, `nota`, `quando` |
| `rede` | Perda ou ganho de conexões (%) | `valor`, `legenda`, `quando` |
| `pictograma` | Pessoas por grupo | `titulo`, `a{rotulo, valor}`, `b{rotulo, valor}`, `selo`, `quando` |
| `checklist` | Critérios, o que muda | `titulo`, `itens[]`, `destaque`, `nota`, `quando` |
| `passos` | Atalho IA: passo 1, 2, 3 | `titulo`, `itens[{texto, quando}]` |
| `linha` | Série no tempo | `destaque`, `legenda`, `serie[[rotulo_x, valor, rotulo_opcional]]`, `casas`, `quando` |
| `cta` | Tela final | `sobretitulo`, `perfil`, `nome` (assinatura oficial: "Robson Santos da Silva, Dr."), `fontes[]` |

A escala dos gráficos tem de ser honesta: um corte de 5% aparece pequeno. Não exagere para impressionar.

## Passo 4. Render

```bash
git clone --depth 1 https://github.com/cigrobson/rss-midia-social && cd rss-midia-social
# 1) conferência: quadros parados de cada cena
python3 -I gerador/animar/animar.py roteiro.json --voz voz.mp3 --palavras words.json --formato vertical --tempo 1.0 --saida out/reel.mp4 --quadros
# abra os PNGs de out/reel_quadros/ com Read; corrija cortes, sobreposições e textos longos no JSON
# 2) vídeo final (cerca de 2 min para 40 s)
python3 -I gerador/animar/animar.py roteiro.json --voz voz.mp3 --palavras words.json --formato vertical --tempo 1.0 \
  --trilha gerador/animar/audio/trilha_piano.mp3 --efeito gerador/animar/audio/swish_papel.mp3 --saida out/reel.mp4
```

Requisitos já presentes no ambiente: Chrome em `/usr/bin/google-chrome`, Playwright (Python), ffmpeg, numpy, Pillow. As fontes (Fraunces e IBM Plex, licença OFL) estão em `gerador/animar/fontes/`.

Depois do render, extraia 2 ou 3 quadros do MP4 final com ffmpeg e confira com Read. Confirme que a primeira frase da narração aparece nos primeiros 2 s.

## Passo 5. Som

- Reaproveite `gerador/animar/audio/trilha_piano.mp3` (instrumental do ElevenLabs Music, gerado na conta de RSS) e `swish_papel.mp3`. Isso evita gastar cerca de 900 créditos por vídeo.
- Trilha nova só se RSS pedir: `creative_generate_in_flow` com `node_type` `music`, `model_id` `eleven_music_v2_5`, instrumental, sem voz cantada. Grave em `gerador/animar/audio/` com nome descritivo.
- O script já faz o ducking (trilha baixa sob a voz) e normaliza para -14 LUFS.

## Passo 6. Entrega

1. Copie o MP4 para `posts/AAAA-MM-DD-slug/`, faça commit com autor `cigrobson <cigrobson@users.noreply.github.com>`, push para main e confirme com curl que o link raw responde 200.
2. Atualize ou crie o rascunho no Metricool com o vídeo (Instagram `type` REEL; YouTube `type` short ou video). Marque conteúdo sintético: Instagram `isAiGenerated` true, YouTube `isAiGeneratedContent` true (a voz é clonada).
3. Envie o vídeo com SendUserFile e informe os créditos gastos (voz + transcrição; trilha, se houver).
4. Nada é publicado sem o "ok" de RSS.

## Identidade visual

Fixa, definida em `gerador/animar/paletas.json`: fundo papel neutro `#F6F5F1`, texto azul-marinho `#13233A`, títulos em Fraunces, texto em IBM Plex Sans, rótulos em IBM Plex Mono, grão de papel leve. Cor de destaque por pilar: Dado da semana `#C23B22`, IA nas organizações `#1F5F7A`, Tendências `#2F6B4F`, Atalho IA `#94600F`. Não troque a identidade por conta própria.

## Fotos

Só se o tema exigir e com licença livre e crédito (Wikimedia Commons, Unsplash). O ambiente costuma bloquear downloads desses sites: nesse caso peça a RSS que anexe a imagem.

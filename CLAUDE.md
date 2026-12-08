# Canteiro Venda na Obra — Stories agendados no @vendanaobra

> **01/12/2026, pedido do Diego: "story não quero mais motor".** Desligados: Publicar Story, Story fato do dia,
> Publicar foto no feed e Renovar token. **Fica só o carrossel diário das 12h20** (Publicar carrossel + Relógio do
> carrossel + Testes), que fecha com "Comenta CADERNO"; quem responde CADERNO é o `vno-amostra`.

Pipeline de agendamento de **Stories** (o app do Instagram não agenda Story).
O Diego sobe as mídias de manhã pelo navegador do celular e cada uma vai ao ar
no horário marcado, sem ele tocar no aparelho durante o dia. Uso no `README.md`.

## As decisões, e por que elas

- **A entrada é um botão no cartão do Canteiro** (04/09/2026, 2ª rodada). A
  primeira versão pedia que o Diego renomeasse cada arquivo para `0930-x.jpg`;
  ele recusou — com razão, é trabalho manual num aparelho onde renomear é
  chato. Agora cada cartão de story do app leva um botão que abre a página de
  envio **já com o dia e a hora daquele cartão**: ele escolhe a mídia e pronto.
- **O nome do arquivo continua sendo o agendamento por baixo** — só que agora
  quem o monta é a página (`AAAA-MM-DD-HHMM-slug.ext`). O contrato entre as
  duas metades é o `RE_NOME` de `fila.py`, e tem teste
  (`test_nome_que_a_pagina_de_envio_monta`): se esse formato deixar de ser
  entendido, o Story não sai com hora errada — ele é ignorado em silêncio.
- **A mídia nunca entra no histórico do Git.** Vídeo commitado incha o
  repositório para sempre. A branch `entrada`, que a página grava, é sempre um
  commit **órfão** reescrito a cada envio e a cada publicação: guarda só o que
  está na fila. A Release `fila` é a outra porta (arquivo anexado à mão) e a
  `pronto` é a hospedagem temporária — a Graph API não aceita upload direto,
  ela exige uma URL pública para vir buscar a mídia. `fila` e `pronto` são
  separadas porque, sendo uma só, o arquivo já normalizado voltaria a ser lido
  como entrada nova na rodada seguinte.
- **Repositório público**: Actions ilimitado (cron de 10 em 10 min) e URL de
  mídia pública. Consequência aceita: o que está na fila é acessível por URL
  por algumas horas — e vai virar Story público mesmo.
- **Sem data no nome, o horário é a PRÓXIMA ocorrência.** Passou há menos de
  `atraso_max_min` (90 min) é hoje; passou há mais, é amanhã. Cobre os dois
  casos reais: o cron do GitHub atrasando e o `0800-x.jpg` subido às 14h.
- **Nome sem horário é IGNORADO**, não publicado na hora. Foto que veio direto
  da galeria (`IMG_20260904_093012.jpg`) publicada "agora" é pior que nenhuma.
- **1 Story por arquivo, 2 arquivos por execução, teto de 12/dia.** O limite da
  API é 100 publicações/24 h e a cota é conferida antes de cada publicação.

## O Artifact não consegue publicar sozinho — e por que a página existe

O Canteiro é um **Artifact**, e a plataforma bloqueia por CSP toda chamada de
rede da página (fetch, XHR, WebSocket para qualquer host). Não há capability de
armazenamento de arquivo que o GitHub Actions consiga ler depois: `db` só é
lido por Claude e pelos visitantes da página, e não existe capability `assets`
para este usuário. **Então o upload não pode acontecer dentro do Canteiro** —
não é escolha de desenho, é limite da plataforma.

O que dá para fazer, e é o que está no ar: o cartão leva um link externo com o
dia e a hora nos parâmetros (`?d=2026-09-05&h=0800&t=Tiro+de+alerta`), e a
página de envio abre pronta. Custa um salto de tela; poupa toda digitação.

⚠ **O upload direto para uma Release é impossível do navegador**:
`uploads.github.com` não responde ao preflight de CORS (conferido — devolve
400). A `api.github.com` responde, e é por isso que a página grava numa branch
por Git Data API, e não como asset de Release.

⚠ A página precisa de um **PAT fine-grained** do Diego, guardado no
localStorage do celular. Escopo mínimo: só o repo `canteiro-stories`, só
**Contents: Read and write**. Contents não permite mexer em
`.github/workflows` (isso exige a permissão Workflows, separada), então uma
chave vazada não consegue trocar o que o Actions roda — mas consegue editar
`publicar_story.py`, que roda com os secrets do Instagram no ambiente. É o
motivo de o escopo ser o mínimo e de a chave não ir para lugar nenhum além do
navegador dele.

## Pontuação de mercado: sem travessão e sem ponto e vírgula (27/09/2026)

Pedido do Diego, o mesmo aplicado ao site vendanaobra.com.br: slide e legenda não levam travessão
nem ponto e vírgula, porque os perfis e sites grandes do mercado não usam. O texto nasce limpo no
app Canteiro (as legendas de Reels e carrosséis e os slides foram reescritos frase a frase em
27/09), e `carrossel.py` passa tudo por `sem_pontuacao_pesada` antes de desenhar e publicar. O
teste `test_sem_travessao_nem_ponto_e_virgula` reprova o `docs/carrosseis.json` que voltar a ter
algum dos dois.

## O calendário assinado do iPhone (07/09/2026)

`docs/canteiro-stories.ics` não é do robô: é o **alerta** que avisa o Diego de subir cada
story no horário, com o roteiro do cartão dentro do evento. O iPhone dele **assina**
`https://diegohenriquemoraes-eng.github.io/canteiro-stories/canteiro-stories.ics` (o Pages
serve como `text/calendar`), então o arquivo no ar É o calendário — nada é importado à mão.

Quem gera é `Perffec\Claude\Canteiro\gerar_ics.py`, no PC, lendo o próprio Canteiro
(`canteiro-vno.html`, fora deste repo): ele escreve aqui, commita e dá push. **Toda mudança de
quantidade ou horário de story obriga a rodar o script** — a versão anterior ficou tocando 5
alertas por dia com o Canteiro já em 9, e ninguém viu por semanas.

⚠ Nada neste repo regenera esse arquivo: se o Canteiro mudar e o script não rodar, o calendário
mente em silêncio. E o push precisa de `git pull --rebase` antes — o publicador commita da nuvem
a cada story.

## Arquivo grande sobe em pedaços (04/09/2026)

Um vídeo de 75 MB levou **422** da API de blobs — *"Sorry, your input was too
large to process"*. O limite é do servidor do GitHub e aparece bem antes dos
100 MB da documentação, então otimizar o envio não resolve. (Antes disso, o
mesmo arquivo dava "Load failed": a página montava o base64 na mão e
materializava o vídeo três vezes na memória do Safari. Agora usa
`FileReader.readAsDataURL`; foi essa correção que fez o upload chegar até o
servidor e o erro mudar de cara.)

Acima de **6 MB** a página fatia:

    2026-09-04-1930-solucao.mp4.p1de9  …  .p9de9   (pedaços)
    2026-09-04-1930-solucao.mp4.partes.json        (bytes, sha256, nº de partes)

A extensão fica **antes** do sufixo de propósito: o item remontado precisa
continuar sendo `.mp4` para `RE_NOME` e o filtro de extensões funcionarem sem
mudar nada. Os pedaços, esses, não têm extensão de mídia — se o manifesto
faltar ou o envio parar no meio, nada disso é confundido com Story pronto.

`fila.juntar_partes` junta antes de qualquer decisão e **só aceita conjunto
completo**; faltando pedaço, o nome vai para o log e espera a próxima rodada.
`fila.baixar_montado` confere **tamanho e um sha256 por pedaço** (`sha256_partes`
no manifesto) e levanta dizendo QUAL pedaço não bateu — Story truncado no ar é
pior que Story não publicado. O hash é por pedaço e não do arquivo inteiro
porque o inteiro obrigava o celular a carregar 75 MB de uma vez. Coberto por
`testes/test_partes.py`.

O segundo "Load failed" do dia veio **depois** do fatiamento, sem dizer em qual
dos 13 uploads caiu — era só a rede oscilando, mas um pedaço caindo derrubava o
envio inteiro. Desde então `api()` na página **tenta cada chamada até 3 vezes**
com pausa crescente, o erro final nomeia o passo ("pedaço 4/13 de X: Load
failed"), a tela mostra o pedaço em andamento, e um **Wake Lock** segura a tela
acesa durante o envio (tela apagando é o Safari suspendendo a aba).

## Armadilhas já pagas (04/09/2026, construção)

- **`-shortest` truncava o clipe esticado.** Vídeo de 2 s é estendido para 3 s
  (mínimo da API), mas o `tpad` estica só o vídeo: o áudio continuava com 2 s e
  o `-shortest` cortava a saída de volta para 2,02 s — devolvendo à API
  exatamente a duração que ela acabou de recusar. Agora é `-af apad` com o
  `-t` mandando na duração.
- **Mapear as streams na mão.** Com `filter_complex` e duas entradas (a
  segunda é o `anullsrc` para vídeo mudo), deixar o ffmpeg escolher a faixa de
  áudio dá silêncio em vídeo que tinha som. `-map [vout]` + `-map 0:a:0` ou
  `1:a:0`.
- **O GitHub serve TODO asset como `application/octet-stream`**, mande-se o
  que mandar no upload — conferido, não adianta tentar `image/jpeg`. Quem
  identifica a mídia para o Instagram é a **extensão no fim da URL**, então o
  nome do asset precisa terminar em `.jpg`/`.mp4`. É o mesmo caminho que o
  pipeline dos Reels do Palavra Viva usa em produção desde 24/07, inclusive
  para imagem (as capas), então está comprovado.
- **Log de Actions de repo público é público.** O token renovado pelo
  `refresh_token.py` **não** é mascarado (o mascaramento automático só cobre o
  valor já cadastrado como secret), então no runner ele nunca é impresso: sem
  `REPO_PAT` o workflow falha de propósito, pedindo renovação pelo PC. O `log()`
  do publicador também mascara os segredos por conta própria.
- **HEIC do iPhone** não é decodificado pelo ffmpeg do runner: passa antes pelo
  `pillow-heif`. Sem isso o Story morreria num erro de codec que só apareceria
  à noite, com o perfil vazio.

## A página mostra METADE da fila (08/09/2026)

O publicador lê **duas portas** (`publicar_story.py`): a Release `fila` e a branch
`entrada`. A página de envio (`docs/index.html`) lê **só a branch** — o `Na fila (N)`
que o Diego vê no celular ignora tudo o que estiver anexado à Release.

Achado em 08/09, ao cancelar os stories de 09/09: a página mostrava 2 na fila
(07:30 e 09:30, os dois removidos) e havia um terceiro invisível para ele,
`2026-09-09-1100-indice.jpg`, anexado à Release em 07/09. Ou seja, **cancelar
pelo que a página mostra não cancela o dia**.

Correção do mesmo dia: **`conferir_fila.py` passou a ler as DUAS portas** (era só a
branch) e a tratar o 404 da branch inexistente como fila vazia — `entrada_remover`
apaga a ref quando não sobra nada, e o conferidor quebrava justamente no dia em que
a fila zerava. A página (`docs/index.html`) continua mostrando só a branch: quem quer
saber o que vai ao ar amanhã roda `python conferir_fila.py`.

## O que NÃO existe, e não adianta procurar

**Story publicado por API é mídia pura**: sem sticker de link, enquete, quiz,
música, menção, localização ou hashtag clicável. Não é limitação deste código
— o Meta Business Suite também não faz. Story que precise de sticker tem de
ser postado à mão.

## NO AR desde 04/09/2026

App Meta **vendanaobra** (id 1910368269635506, já existia) com o caso de uso
"API do Instagram" e as permissões `instagram_business_basic` e
`instagram_business_content_publish` prontas. Conta `@vendanaobra` aceita como
**Testador do Instagram**, token de longa duração gerado e gravado no secret
`IG_ACCESS_TOKEN`. Diagnóstico do dia:

    conta do token: @vendanaobra (id 28458102257148998)
    cota do Instagram: 2/100 publicações nas últimas 24 h

⚠ **O id que a API usa NÃO é o do painel.** O Studio da Meta mostra
`17841470188725651`; o que `graph.instagram.com/me` devolve — e o único que
funciona — é `28458102257148998`. É por isso que `IG_USER_ID` deixou de ser
cadastrado à mão: `descobrir_ig_id()` pergunta ao próprio token.

⚠ **Desde 26/09/2026 o que publica é o `META_TOKEN`** (token de sistema, graph.facebook.com,
id 17841470188725651) — ver "Carrossel publicado sozinho". Este bloco e o seguinte descrevem o
token de login, hoje invalidado e mantido só como fallback.

Para diagnosticar depois: **Actions → Publicar Story → Run workflow →
dry_run**. Ele confere a credencial ANTES de olhar a fila (com a fila vazia
sairia antes de testar, que é justamente quando se quer testar) e não publica
nada.

## O token não para sozinho — como isso foi fechado (04/09/2026)

O Diego pediu "de forma que nunca pare". O que derruba um pipeline assim não é
o prazo do token (60 dias, renovável para outros 60 a cada vez) — é a renovação
falhar **em silêncio**. Três camadas, todas no ar e testadas no mesmo dia:

1. **Renovação SEMANAL** (segunda, 11:20 UTC), não mensal: dentro de uma
   validade cabem ~8 tentativas, então uma falha isolada não custa nada.
2. **O prazo mora no repositório** (`token.json`, commitado a cada renovação):
   qualquer execução sabe quanto falta sem precisar do segredo, e o publicador
   avisa no log quando entra nos últimos 21 dias (`ALERTA_DIAS`).
3. **Falha vira issue, e issue vira e-mail** — na renovação e também na
   publicação (`if: failure()` nos dois workflows, com guarda para não empilhar
   issue nova a cada rodada). Foi assim que o ES perdeu metade da esteira por
   sete dias em agosto: o vigia media silêncio, e meia-falha não é silêncio.

⚠ `refresh_token.py` regrava o MESMO token quando a Meta recusa renovar por
idade (<24 h). Parece inútil e não é: é o que prova, no dia do setup, que o
`REPO_PAT` tem permissão de gravar secret — em vez de descobrir isso dois meses
depois, no dia em que a renovação era necessária.

Teste real de 04/09: `Pelo último registro, faltavam 59 dias. Token renovado:
válido por mais ~59 dias. Secret IG_ACCESS_TOKEN gravado com o REPO_PAT.`

**O que ainda poderia parar, e é aceito:** repositório 60 dias sem atividade faz
o GitHub desativar os crons (improvável — cada publicação e cada renovação
commita). E o `REPO_PAT` foi criado sem expiração de propósito: com prazo, ele
seria a peça que vence e derruba o resto.

**O caminho que nunca expira mesmo**, se um dia valer a pena: token de *System
User* de Portfólio Comercial. Não tem prazo nenhum, mas exige a API com login do
**Facebook** (`graph.facebook.com`), a conta vinculada a uma Página e reescrever
a publicação. Foi apresentado ao Diego em 04/09 e ficou para depois.

## Pendências do Diego

Nenhuma. Chave do GitHub, token do Instagram e `REPO_PAT` foram feitos em
04/09/2026.

⚠ A regra de "app OAuth precisa estar em produção senão o token morre em 7
dias" é do **Google/YouTube**, não da Meta — foi copiada por engano para cá na
primeira versão. O app da Meta do Palavra Viva Reels roda em
**desenvolvimento** e publica desde 24/07 sem isso; o que vale aqui é o token
de longa duração de 60 dias, renovável.

## Contexto que não está no código

Em **21/08/2026** o Diego tirou os carrosséis do @vendanaobra da publicação por
API, com receio de a automação prejudicar a entrega do perfil. Ele pediu esta
automação de Stories mesmo assim, em 04/09 — e Story é caso diferente
(efêmero, fora do ranking do feed). Se a entrega do perfil cair, esta é a
primeira variável a olhar.

## O conteúdo virou construção civil, não esquadria (22/09/2026)

Decisão do Diego, respondendo a pendência aberta desde 14/08 ("nicho estreito
ou construção inteira?"): **construção inteira**. Os 4 dias que restavam no
Canteiro (22 a 25/09) foram refeitos e o ciclo foi até **21/10** — 30 dias.

- Pauta: **marketing, vendas e posicionamento**. Instalação saiu.
- Vocabulário técnico de esquadria (perfil, espessura de vidro, nome de linha)
  fora do texto: o exemplo é a empresa da construção, qualquer que seja o
  produto que ela vende.
- O Reel da manhã deixou de ser "história da Fesqua" e virou **"história com
  número"**: caso real da operação, contado pelo Diego. É o formato que a
  síntese mensal do cérebro mediu como o que mais entrega (mediana 485 contra
  125 dos demais Reels maduros). Número redondo, sem nome de cliente.
- Quantidade e formato **não mudaram**: 1 carrossel 12h30 (8 slides, capa
  ≤ 15 palavras, slide 12-18 — régua de 26/09), 2 Reels (09h00 e 19h30 desde 30/09, eram 07h30 e 19h30, ≤ 30 s, sem música) e 4 stories
  (08h50 alerta desde 30/09, era 07h30 · 12h enquete · 16h prova social · 19h30 solução + oferta).
  Reset de stories na quarta e na sexta; terça a oferta é o Venda 10x.

Dois ajustes no app no mesmo dia:

- **Saiu o botão "Copiar gancho + CTA (teleprompter)"** dos Reels — o Diego não
  usa mais. O CTA era visível SÓ por esse botão, então passou a aparecer dentro
  de "Roteiro completo"; sem isso ele sumiria do app inteiro.
- **"Copiar a frase da tela"** nos cartões com enquete copiava a frase base
  **mais** a pergunta **e** as opções. Agora `fraseDoStory` corta no primeiro
  marcador de sticker (`enquete`, `caixinha`, `quiz`, `cliffhanger`) e devolve
  só o que vem antes; quando o sticker é o cartão inteiro, devolve só a
  pergunta dele, sem as opções. Sem aspas em lugar nenhum, devolve a instrução
  inteira — cortar no marcador deixaria um pedaço de frase.

⚠ Depois de mexer no conteúdo: `python exportar_carrosseis.py` (aqui) **e**
`python Perffec\Claude\Canteiro\gerar_ics.py` — o segundo faz pull, commit e
push sozinho, mas exige este repo limpo antes.

## Artes do carrossel (04/09/2026) — `docs/carrossel.html`

O carrossel é o **único post que o Diego publica à mão**: a Graph API não coloca música em
nada que publica, e é a música fixa que joga o carrossel na aba de Reels (exigência da ROTA
100K). Reels e Stories continuam automáticos.

Como funciona: `exportar_carrosseis.py` lê os slides já escritos no app Canteiro
(`Desktop\Perffec\Claude\Canteiro\canteiro-vno.html`, avaliando o array `DIAS` com node) e
grava `docs/carrosseis.json`. A página desenha as artes **em canvas, no próprio celular** —
1080x1350, fundo branco, navy `#071025`, acento champagne `#D8B888`, fonte Archivo, `@vendanaobra`
e `n/total` no rodapé; o último slide inverte para navy, que é o CTA.

**Nenhuma imagem é commitada, de propósito**: 3 carrosséis/dia × 8 slides encheriam o repositório
para sempre. O texto pesa alguns KB; o pixel nasce e morre no aparelho.

Botões: **Salvar as 8 no rolo da câmera** (`navigator.share` com os arquivos), *Baixar uma a uma*
(para o computador; uma a cada 400 ms, porque o Chrome recusa rajada) e *Copiar a legenda*.

⚠ **Armadilha paga em 05/09/2026**: o Diego clicou em salvar no iPhone e nada desceu — ele tinha
aberto a página num **navegador embutido de app** (o print mostrava o "X" no topo, não a barra do
Safari), e webview não baixa arquivo. Mesmo no Safari, `<a download>` com `data:` vai para
Arquivos, não para Fotos, e uma rajada de 8 é bloqueada. O que funciona no iPhone é
`navigator.share({files})` — e os `File[]` têm de estar **prontos antes do clique**: gerar blob
dentro do handler estoura o gesto do usuário e o iOS recusa o compartilhamento. Onde nem Web
Share existe, a página passa a ensinar o caminho que nunca falha: segurar o dedo na imagem →
"Adicionar às Fotos"; e detecta webview para avisar antes do clique.

**Validado no iPhone do Diego em 05/09/2026**: botão dourado → folha do iOS → *Salvar em Fotos*,
as 8 de uma vez. Duas coisas foram necessárias além do Web Share: o botão de download **some no
celular** (era nele que ele clicava, e salva em Arquivos, não em Fotos) e o link do app carrega
`?v=` — o Safari tinha segurado a versão anterior em cache e ele via os botões antigos. Ao mexer
nesta página, subir o número da versão no `linkArtes()` do app.

**Frases curtas (14/09/2026).** O Diego viu o carrossel do dia ("Uma semana de atraso…", 15
palavras na capa) e pediu texto mais curto — a regra vale para o @vendanaobra e para a Perffec.
Os 11 carrosséis de 15/09 a 25/09 foram reescritos no app: **capa ≤ 8 palavras, slide ≤ 8, uma
ideia só** (mediana caiu de 12 para 8 palavras). A letra subiu junto em `carrossel.html` (capa
82→100 px, slide 62→78), senão sobrava meia tela vazia; o laço ainda encolhe quando não cabe.
Toda peça nova segue esta régua; o `linkArtes` foi para `?v=3`.

**Frase concreta (26/09/2026) — substitui a régua de 14/09.** Medição pela Graph API de 31
carrosséis de 6-9 slides: alcance não responde a texto (mediana 125 na mini-aula, 169 na frase
média de 05-13/09, 145 na frase curta), mas o engajamento por pessoa alcançada caiu junto com o
texto — salvos + compartilhados por 1.000 alcançados: 16 → 15,6 → **9,4**. Os melhores tinham
número, fala entre aspas ou cena; a régua de 8 palavras empurrava para o aforismo. Com o sim do
Diego, os 26 carrosséis de 26/09 a 21/10 foram reescritos: **slide de 12 a 18 palavras com um
elemento concreto obrigatório** (número, fala entre aspas, cena com hora/lugar ou passo numerado),
**capa ≤ 15 palavras** entregando a conclusão, **um slide "para usar amanhã"**, legenda de **700 a
1.500 caracteres** com o aprofundamento. Número inventado continua proibido: conta de exemplo leva
"Exemplo:". A letra não mudou (78/100 px; o laço encolhe e coube em todos). O de 17/10 trocou de
ângulo ("Diferencial sem prova não vende") porque repetia o de 25/09, o pior do mês.
Régua em **10/10/2026**: salvos + compartilhados por 1.000 alcançados ≥ 15. Relatório:
`Perffec\Claude\Instagram-vendanaobra\Analise-carrosseis-texto-curto-vs-longo-2026-09-26.md`.

⚠ **Depois de mexer nos carrosséis do app, rodar `python exportar_carrosseis.py` e dar push** —
senão a página segue mostrando os slides antigos.

## O horário do story: o que dá para prometer (05/09/2026)

O Diego perguntou se o story sai na hora exata. A resposta honesta é **quase sempre, não
sempre** — e vale saber por quê.

**O cron do GitHub não é pontual.** Medido em 05/09: `*/10 * * * *` entregou execuções às
03:04, 07:29, 10:30, 13:13 e 15:20 — de 6 a 9 por dia, com buracos de até 4 horas. O story
marcado para as 16h só saiu (16h09) porque a execução foi disparada à mão. O GitHub engole
disparo agendado quando a fila de runners aperta, e ela aperta nos minutos redondos.

Três defesas, todas no ar:

1. **Cron em minutos quebrados** (`3,13,23,33,43,53`) — pega melhor que os redondos.
2. **O robô espera a hora certa.** Se ele acorda antes e o próximo story está dentro de
   `esperar_ate_min` (25 min), o job **dorme até o horário** e publica no minuto marcado.
   Minuto de runner em repositório público é ilimitado: esperar não custa nada, e é isso que
   faz o horário escrito no app valer de verdade.
3. **`concurrency`** no workflow — com a espera, duas execuções podiam se sobrepor e publicar
   o mesmo story duas vezes. Agora é uma de cada vez, e a que chega enquanto outra roda fica
   **pendente**: quando o vigia morre, o sucessor já está na fila e assume na hora.
4. **Disparos de 3 em 3 horas** (`7 0,3,6,9,12,15,18,21`), contra 5h50 de vida do vigia — a
   sobreposição é grande de propósito, porque um disparo isolado pode ser engolido.
   ⚠ **O cron é UTC**: esses horários são 21:07, 00:07, 03:07, 06:07, 09:07, 12:07, 15:07 e
   18:07 em Brasília. Errar isso é fácil e desloca a cobertura em três horas.

O que ainda pode atrasar: acordar **depois** da hora, quando o GitHub some por horas. Aí o
`atraso_max_min` (90) garante que o story sai assim que o robô acordar, em vez de pular para o
dia seguinte. Se isso incomodar, o passo seguinte é um despertador fora do GitHub (Cloudflare
Worker ou cron-job.org chamando `workflow_dispatch`) — depende de o Diego criar a conta.

## Modelo fixo do carrossel e letra dos grandes (03/10/2026) — vale por cima do A/B abaixo

O carrossel de 03/10 caiu no dia "tipográfico" do A/B, saiu com letra gigante e o Diego **apagou do
perfil**. O de 02/10 ("Quando o cliente diz vou fazer mais um orçamento...") é o **modelo fixo**: capa
estilo tweet (foto, "Diego Moraes", @vendanaobra) todo dia, miolo branco com o filete dourado, último
slide marinho. `variante_capa` devolve sempre "tweet" a partir de 02/10. **Teste A/B encerrado**, não
reabrir.

A letra caiu para a dos grandes, medida no Chrome em 03/10 nos carrosséis estilo tweet de Hormozi e
Justin Welsh (convertido para slide de 1080 px): texto corrido ~48 px regular, nome ~44 px negrito,
@ ~40 px cinza. Fonte deles: Chirp/Helvetica, então trocamos a Archivo pela **Inter**
(`fontes/Inter.ttf`, Google Fonts, eixos opsz + wght). Tamanhos em `carrossel.py`:

| Peça | Antes | Agora |
|---|---|---|
| Miolo | 78 px / 500 | **48 px / 400**, entrelinha 1,3 |
| Capa tipográfica e 2ª capa | 100 px / 800 | 56 px / 700 |
| Frase da capa tweet | 84 px / 600 (66 com número) | 54 px / 500 (50 com número) |
| Nome · @ | 46 · 36 | 44 negrito · 38 cinza |
| Número do quadro · rodapé | 150 · 34 | 120 · 30 |

O "2/10" da segunda capa saía sobreposto ao "1/10" (desenhava a capa e escrevia por cima); corrigido
com `desenhar(..., peso_capa=True)`.

## Carrossel em 10 slides com teste A/B da capa (02/10/2026)

Decisão do Diego depois da pesquisa de layout (nota no Cérebro, `Instagram @vendanaobra`, 02/10):
só texto é minoria entre os grandes (Primo Rico, Thiago Reis e Hormozi abrem com rosto + nome
estilo tweet), e o nosso melhor carrossel (05/09, 2.118 views) tinha rosto.

- **Capa alterna dia sim, dia não** (`variante_capa` em `carrossel.py`, desde 02/10): par a partir de
  02/10 = **tweet** (foto `fontes/avatar-diego.jpg`, "Diego Moraes", @, frase e, se o carrossel tiver
  `capa_numero` no app, o quadro marinho com 1 ou 2 números); ímpar = **tipográfica** (a de sempre).
  O miolo é igual nas duas. O estado grava `capa` e `slides` de cada publicado.
- **10 slides** de 02 a 15/10 (eram 6): 1 capa · 2 **segunda capa** (o Instagram reexibe o post a partir
  do slide 2; desenhada com o peso da capa) · 3-8 a história · 9 "para usar amanhã" · 10 palavra-chave.
  Reescritos no app só com o que já estava no slide e na legenda; backup em
  `Perffec\Claude\Canteiro\canteiro-vno-BACKUP-2026-10-02-antes-carrossel-10-slides.html`.
  De 16/10 em diante seguem com 8 slides até a próxima rodada de pauta, que já deve nascer com 10.
- `capa_numero` passa pelo `exportar_carrosseis.py`. `docs/carrossel.html` (página antiga de artes
  manuais) **não** foi atualizada: não é mais usada para postar.
- **Régua em 31/10**: (salvos + compartilhamentos) por mil alcançados, tweet × tipográfica, e views
  contra a mediana de 378 dos carrosséis de letra grande de setembro. Vencedor vira capa fixa.

## Relógio do carrossel (28/09/2026) — o cron do GitHub engoliu o dia

Em 28/09 nenhum dos seis crons do `carrossel.yml` disparou (e em 27/09 o primeiro chegou
4 h atrasado; saiu 15h18 em vez de 12h30). O de 28/09 saiu na mão às 16h40. Correção:
`relogio.yml` + `relogio.py` (mesmo vigia do `posts-vendanaobra`): acordado 5h50 por
disparo, chama o `carrossel.yml` sem `agora` às 05h30, 10h30, 12h45, 14h30 e 17h30 se não
houve execução desde a hora — o `carrossel.py` dorme até o horário do dia (acorda até
150 min antes) e o `state_carrossel.json` impede duplicata. Horário novo na pauta fora
dessas janelas → acrescentar na tabela `RELOGIO_SLOTS`.

## Carrossel publicado sozinho, 12h12, sem música (26/09/2026; 12h30 até 12/11/2026)

**12/11/2026: o carrossel passa a sair às 12h12** (Diego), de 13/11 em diante: `HORA` no `carrossel_viral.py` e os disparos do `carrossel.yml`. Os Reels do Canteiro VNO passaram para 09h12 · 15h12 · 19h12 no mesmo dia.

Decisão do Diego: o carrossel deixou de ser a única tarefa manual do dia. A música (que a Graph
API não põe) era o único motivo de ser manual, e a medição de 26/09 não mostrou ganho de alcance
com ela — ele preferiu assumir o risco. O cartão do carrossel **saiu do app Canteiro** (o texto
continua em `DIAS[].carrosseis`, que é de onde `exportar_carrosseis.py` lê).

| Peça | Onde |
|---|---|
| Publicador | `carrossel.py`: lê `docs/carrosseis.json`, desenha os slides igual a `docs/carrossel.html` (Pillow + `fontes/Archivo.ttf`), hospeda na Release `pronto`, cria os containers `is_carousel_item` + `CAROUSEL` com a legenda e publica |
| Workflow | `carrossel.yml`: disparos 11:11, 11:47, 12:03, 12:11 BRT (quem acorda antes DORME até 12:12) e repescagem 13:41 e 15:07; `agora` no Run workflow publica o de hoje na hora |
| Estado | `state_carrossel.json` (versionado). Antes de publicar, confere o PERFIL: legenda igual nas últimas 30 h = já publicado |
| Token | secret **`META_TOKEN`** = token de sistema da Meta (não expira, `instagram_content_publish`), via `graph.facebook.com/v21.0` e id business `17841470188725651` |

Primeiro publicado: 26/09/2026 13:15, `18354495076217403` (8 slides).

**Os stories também saem pelo `META_TOKEN` desde 26/09/2026.** O `IG_ACCESS_TOKEN` (login do
Instagram) foi invalidado pela troca de senha ("The session has been invalidated because the user
changed their password"); `publicar_story.py` passou a usar o token de sistema do mesmo jeito que o
carrossel — `credencial()` escolhe `META_TOKEN` + `graph.facebook.com/v21.0` + id business
`17841470188725651`, e só sem ele cai no par `IG_ACCESS_TOKEN`/`IG_USER_ID` do
`graph.instagram.com`. **Cada token com o seu id**: o `IG_USER_ID` (28458...) não vale no Graph do
Facebook, e o 17841... não vale no do Instagram — por isso o `IG_USER_ID` é ignorado com o
`META_TOKEN`. O fluxo do story é o mesmo nos dois: `POST /{id}/media` com `media_type=STORIES` +
`image_url`/`video_url`, espera `status_code FINISHED`, `POST /media_publish`.

- O **Renovar token** (`token.yml`) saiu do agendamento: o token de sistema não expira, e o de
  login morto não tem renovação que salve. Ficou manual para o dia em que alguém gerar outro
  token de login; token invalidado ali é aviso no log (`refresh_token.token_morto`), não issue.
- O aviso de "token vence em N dias" (`token.json`) só aparece quando o publicador está no
  fallback — com `META_TOKEN` não há prazo.
- Diagnóstico continua sendo **Publicar Story → Run workflow → dry_run**: diz
  `conta do token (META_TOKEN): @vendanaobra` e a cota, sem publicar nada.

⚠ **Nenhum story saiu de 16/09 a 26/09/2026 e ninguém soube.** O token de login já estava
invalidado em 20/09 (não 26/09), e o vigia tratava `SystemExit` com `return`: log "vigia parou",
job VERDE, o alarme de issue nunca disparou. A fila não estava vazia — tinha três stories presos
(`2026-09-16-1100-indice.jpg` e `2026-09-23-1100-indice.jpg` na Release `fila`,
`2026-09-18-1600-5bf6….jpg` na branch `entrada`). Corrigido junto:

- o vigia agora **re-levanta** o `SystemExit` → job vermelho → issue "Story não foi publicado";
- story com data no nome vencido há mais de `vencido_max_h` (24) fica **SEGURADO** na fila (não
  publica, não apaga; log `SEGURADO`). Sem isso, a volta do token despejaria no perfil stories
  de dez dias atrás. Para publicar um segurado: renomear com a data nova; para descartar: apagar
  o asset. Os três acima foram **apagados** em 26/09 por decisão do Diego.

**Regra do Diego (26/09/2026): o ÚNICO story automático é o que ele mesmo sobe e agenda** pela
página de envio (o botão do cartão de story no app Canteiro leva para ela). Nenhum outro robô
põe mídia na fila: o card semanal do Índice do setor (`lp-vendanaobra`, `indice-semanal.yml`)
deixou de ser enviado para cá. O carrossel sai **só no feed** (`carrossel.py`), nunca no story.
Não ligar nenhuma nova fonte automática de story sem ele pedir.

⚠ Mudou texto de carrossel no app? `python exportar_carrosseis.py` e push — é o JSON do repo que o
robô publica, não o app.

## Foto avulsa no feed, agendada (27/09/2026)

Pedido do Diego: foto dele no ACM Talks (Itu, 25/09), recortada 4:5, com legenda no padrão do
Canteiro sobre produzir conteúdo na construção. `feed.py` + `feed.yml` publicam o que estiver em
`feed_agendado.json` (imagem como asset da Release `feed`, apagada depois de publicar). Só feed,
nunca story. A 1ª saiu em 27/09 20:35 (`17987753538117821`); a 2ª está marcada para **04/10
20:35**, com crons fixos nessa data. Item novo com outra data pede cron novo no `feed.yml`.

## Story das 16h vira "comentário do dia" (26/09/2026)

O Diego quase nunca cumpria o story de prova social das 16h (print de aluno, foto de obra). A
prova social diária continua (regra do método), mas a fonte mudou para o que existe todo dia:
**print de um comentário ou direct que chegou hoje ou ontem, com uma linha de resposta**; sem
comentário, **print dos números do Reel de ontem** com a frase "Isso aqui rodou ontem. Quem ainda
não viu, está no perfil." De 15 a 25/09 só um dia ficou sem comentário. Aplicado de 26/09 a 21/10
(23 dias); as sextas seguem com o "Comentário da semana" do placar. Calendário regerado.

## Grade da manhã e CTA da bio (30/09/2026)

Pedido do Diego: o Reel da manhã passou de 07h30 para **09h00** em todos os dias do Canteiro. O tiro de
alerta foi para **08h50** (não 09h00) porque o método manda o tiro de alerta antes das 9h. O `.ics` foi
regerado (SEQ 6). Toda legenda (Reel e carrossel) agora fecha com a pergunta e a linha da bio:
"Siga o @vendanaobra. Desenvolvo empresas da construção a vender mais e de forma previsível." No app
isso está no texto; no `carrossel.py`, `garantir_cta()` é a rede de segurança (teste em `testes/test_cta.py`).

## Realinhamento pelos Funcionários (01/10/2026)

Os 5 GPTs do Afonso revisaram a conta (síntese em `Perffec\Claude\ROTA100K-realinhamento-funcionarios-2026-10-01.md`)
e o Canteiro foi reescrito de 02/10 a 15/10 pelo plano de 14 dias do Nelson.

- **Stories em 2 blocos**: 08:50 · 09:10 · 18:20 · 18:40 (valem para todos os dias, inclusive de 16/10 em
  diante, onde só os horários mudaram). **Uma história só por dia**: 1 fato do dia (imagem, sem CTA) → 2 peça
  oculta + cliffhanger (imagem, com a enquete binária quando faz sentido: quem vota TEM ou NÃO SEI recebe
  direct) → 3 revelação + prova (o VÍDEO do dia, 15-20 s, no carro) → 4 produto como continuação, **um sticker só**.
  O story de prova social das 16h deixou de ser bloco fixo: a prova entra dentro da história.
- **Um CTA por dia, alternado**: dia de dor operacional (Reel de objeção) = Caderno (`vendanaobra.com.br/caderno`),
  dia de dor estrutural (funil, IA) = Raio-X (`vendanaobra.com.br/raio-x`), sábado = oferta forte do Caderno.
  Terça deixou de ser o dia fixo do Venda 10x de 02 a 15/10 (o Raio-X é a porta dele); de 16/10 em diante
  as terças antigas continuam com o Venda 10x até serem reescritas.
- **Reel 09h = objeção real + script** (≤ 30 s, TCCC) e **Reel 19h30 = prova/dinheiro/IA** (IA como detector).
  Cada Reel fecha com UMA palavra-chave no comentário (ORÇAMENTO, MARGEM, FUNIL, PERDIDOS e outras óbvias),
  e a legenda termina com a pergunta, o "Comenta PALAVRA que eu te mando..." e a linha da bio.
  08/10 e 15/10 têm Reel de 7 s com legenda longa. Dias pares: gravar também a versão de 45-65 s (teste A/B).
- **O carrossel deixou de ser pauta própria**: dramatiza o Reel do dia (Certo × Errado, HQ dono × vendedor
  ou caso real), 6 slides, último com a palavra-chave. Continua saindo sozinho às 12h30.
- Backup antes da mudança: `Perffec\Claude\Canteiro\canteiro-vno-BACKUP-2026-10-01-antes-realinhamento.html`.
  O roteiro do Reel (`.say`) aceita quebra de linha: frase sem ponto final, uma por linha.

## Stories em 2 toques por dia (14/10/2026) — vale por cima do formato caixinha de 02/10

O Diego não conseguia cumprir os 4 stories (foto, texto escrito à mão e 7 quadros diferentes na semana).
Ele escolheu o formato de 2 toques, mantendo o mínimo do Afonso e do Stories 10x:
- **08:50 fato do dia: o ROBÔ posta** (`story_fato.py` + `story-fato.yml`). Arte de texto 1080x1920 (navy,
  champagne, Inter) desenhada com as frases do campo `arte` do cartão das 08:50 no app, exportadas por
  `exportar_carrosseis.py` para `docs/fatos.json`. Estado em `state_story_fato.json`. É a exceção, pedida por ele,
  à regra de 26/09 ("o único story automático é o que ele sobe"). Primeira publicação real: 15/10/2026
- **De manhã, até as 10h: caixinha do Plantão da Objeção**, à mão, mesmo quadro todo dia, arte fixa
  `docs/stories-fixos/caixinha-plantao-da-objecao.jpg`, sticker "Manda do jeito que o cliente falou"
- **18:30 vídeo de 15 s** respondendo a caixinha (Compartilhar resposta) ou a fala pronta do dia, e logo depois a
  **oferta** com arte fixa (`oferta-caderno.jpg`, quinta `oferta-raio-x.jpg`) e um sticker de link
- Artes fixas: `python story_fato.py --fixas` redesenha em `saida/stories-fixos/`, copiar para `docs/stories-fixos/`
- Alertas do iPhone: só caixinha (09:00) e vídeo + oferta (18:20). O `gerar_ics.py` passou a avaliar o DIAS com node
  (o fatiador antigo não entendia os dias em JSON e parou de gerar sem aviso)

**Desligado no mesmo dia (14/10/2026)**: o Diego não gostou das artes de texto e voltou a fazer os 4 stories à
mão, com a instrução do cartão (foto sugerida + frases + sticker). O workflow `story-fato.yml` está
**desabilitado** no GitHub (`gh workflow disable`), `docs/fatos.json` vazio e as artes fixas não são mais usadas.
Fica a rotina leve: fato 08:50, caixinha do Plantão da Objeção (mesmo quadro todo dia) até as 10h, vídeo de 15 s
às 18:30 e oferta logo depois. Não religar o robô sem ele pedir.

## Formatos A e C, 5 + 2 por semana (07/12/2026) — vale por cima do automático abaixo

Pedido do Diego em 07/12/2026: o carrossel de frase em 5 slides tinha ~6 salvos+compartilhamentos por mil
alcançados, contra ~15 do formato "Dando nota" de outubro. Agora **5 dias de A ("Dando nota de 0 a 10",
8 slides) e 2 dias de C ("Lista para salvar", 9 slides), C na terça e na sexta**, sempre do tema do Reel das
09h20 do dia. Conteúdo escrito à mão em `conteudo_formatos.py` (08/12 a 31/12) e `conteudo_2027_01.py` (janeiro, temas próprios escritos em 07/12, que valem também para os Reels das 09h20), gravado em
`docs/carrosseis_formatos.json` por `python conteudo_formatos.py` (que confere travessão, ponto e vírgula,
ponto final, frase começando com E/Mas/Ou e CADERNO no último slide). Desenho em `formatos.py`. **Teste de fundo de 08 a
21/12 (Diego, 07/12): dia sim, dia não, começando escuro** (campo `tema` de cada dia; depois de 21/12 fica escuro).
Régua em 22/12: salvos+compartilhamentos por mil alcançados, escuro × claro, dentro do mesmo formato. Dia com formato: o `carrossel.py` publica ele e o `carrossel_viral.py` não entra.
**Fevereiro em diante: escrever os dias novos (um arquivo `conteudo_AAAA_MM.py` no mesmo padrão) antes de 31/01**, senão volta o
automático de 5 slides. Estudo e as 3 opções: `Perffec\Claude\Instagram-vendanaobra\Carrossel-3-opcoes-2026-12-07\`.

## Carrossel todo dia, do Reel do dia (06/11/2026)

**Pedido do Diego em 06/11/2026: volta a ser 1 carrossel por dia, 12h30, com o tema de um dos vídeos do dia.**
**08/12/2026, Diego: o boi de piranha do @vendanaobra passa a ser o RAIO-X.** A palavra do **carrossel** é **RAIO X** e leva ao Raio-X grátis (vendanaobra.com.br/raio-x) pela automação do ChatStart (conta 8689). Carrossel: `CTA`/`CTA_SLIDE` em `conteudo_formatos.py` e `CTA_RAIOX` em `carrossel_viral.py`, de 09/12 em diante (o de 08/12 já tinha saído com CADERNO). **Os roteiros dos Reels NÃO mudam** (Diego, 08/12: "não precisa escrever nos roteiros, só muda no carrossel"); a palavra que ele fala no vídeo já cai na automação 235, que também manda o Raio-X. A 235 está cheia (30 palavras), então em 08/12, 21h, foi criada a automação irmã **238 "RAIO X do carrossel: direct com o Raio-X"** (ativa, exata: raio x, raiox, raio-x, raio), cópia da 235 com "Vi o teu comentário no carrossel". Conferida pelo GET. Ainda não vista num comentário real.

**30/11/2026: o último slide e a legenda do carrossel chamam CADERNO** (pedido do Diego; de 23/11 a 30/11 era AMOSTRA).
`CTA_CADERNO` no `carrossel_viral.py`. O robô `Projetosno-amostra` manda no direct o link do combo Caderno do Vendedor +
Venda Blindada a quem comenta a palavra.

`carrossel_viral.py` (passo do `carrossel.yml`, antes do `carrossel.py`) pega os Reels de hoje, o mais cedo
primeiro (o das 09h), depois os das últimas 24 h, transforma a legenda em slides e grava em `docs/carrosseis_virais.json`.
O carrossel do app (Notas, `docs/carrosseis.json`) tem preferência no dia dele.

**Trava `problemas()` (o erro de 06/11):** o automático publicou "Essa pergunta desmonta a objeção" sem a pergunta,
que só existia na fala do vídeo, e com hashtag e "Siga" num slide. Foi apagado pelo Chrome e refeito à mão com a
pergunta tirada da transcrição ("Até quando você pretende tomar essa decisão?"). Agora o carrossel NÃO sai se:
cita pergunta sem ela entre aspas com "?", cita frase/roteiro sem mostrar, nenhum slide traz o que fazer
(Eu responderia/faria, passos numerados ou fala entre aspas), tem hashtag, "Siga"/"me segue" ou oferta
(bio, caderno, Raio-X) no meio, ou tem menos de 4 slides. Reprovou todos = sem carrossel no dia e o workflow
falha (abre issue). Legenda escrita à mão pelo Diego, sem roteiro, reprova sozinha. Teste: `testes/test_carrossel_viral.py`.

**09/11/2026: o roteiro vem da PAUTA, não da legenda publicada.** Em 08/11 e 09/11 o carrossel não saiu
(workflow vermelho): a legenda que foi ao ar não tinha o roteiro em parágrafos e reprovou ("só 1 slides"),
embora a pauta do dia estivesse completa. `reels_da_pauta()` lê o app publicado em canteiro-vno.vercel.app
(Reels do dia, 09h primeiro); a legenda do Instagram virou reserva. **Pauta sem o dia = volta a depender da
legenda publicada**: quem escreve a pauta do Canteiro VNO mantém sempre dias à frente.

**09/11/2026 (Diego): fundo preto e letra branca em todo carrossel de hoje em diante** (capa tweet e miolo),
filete e número da página dourados (`PRETO`, `CAIXA`, `APAGADO` em `carrossel.py`). O 1º assim:
09/11 13:19, `18078896477725856`. `docs/carrossel.html` (página antiga de artes no celular) não foi trocada.

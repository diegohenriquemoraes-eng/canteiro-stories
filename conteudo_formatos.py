"""Carrosséis de 08/12 a 31/12/2026 nos formatos escolhidos pelo Diego em 07/12/2026:
5 dias de A ("Dando nota de 0 a 10") e 2 dias de C ("Lista para salvar") por semana, intercalados
(C na terça e na sexta). Cada um sai do tema do Reel das 09h20 do mesmo dia na pauta do Canteiro VNO.

Rodar `python conteudo_formatos.py` grava docs/carrosseis_formatos.json, que o carrossel.py publica
com preferência sobre o automático. Pauta nova (01/01 em diante): acrescentar dias aqui no mesmo padrão.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI / "docs" / "carrosseis_formatos.json"
HORA = "12:20"
# 08/12/2026 (Diego): o boi de piranha passa a ser o Raio-X; toda palavra de comentário é RAIO X.
# A automação 235 do ChatStart (e a "Raio X", irmã dela) manda no direct o link do Raio-X grátis.
CTA = "Comente RAIO X que eu envio no direct o diagnóstico grátis que mostra em qual passo você perde venda"
CTA_SLIDE = "Comente RAIO X que eu envio no direct o diagnóstico grátis da sua venda"
BIO = "Siga o @vendanaobra. Desenvolvo empresas da construção a vender mais e de forma previsível"
TAGS = "#vendas #negociacao #construcaocivil"
DOW = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]

# --------------------------------------------------------------------------- formato A
# dia: (fala do cliente ou None, capa quando não é fala, [(nota, resposta, comentário) x3],
#       (resposta nota 10, comentário), por que é 10, para usar amanhã, pergunta, aspas nas respostas)
A = {
    "2026-12-09": ("Gostei, mas preciso amadurecer a ideia", None, [
        (0, "Claro, fica à vontade", "Amadurecer sozinho é esfriar, e você acabou de liberar o sumiço"),
        (2, "O que falta para fechar hoje?", "Pressão logo depois do ‘gostei’ faz o cliente se defender"),
        (5, "Mando mensagem na semana que vem", "Melhor que nada, mas o retorno ficou sem data e sem motivo")],
        ("O que ainda deixa você em dúvida? A gente amadurece isso junto agora",
         "Você traz a dúvida para a mesa enquanto o cliente ainda está interessado"),
        "Dúvida não respondida é a desculpa do sumiço\n\nQuando você pergunta, a dúvida aparece agora, "
        "e não no silêncio do WhatsApp",
        "Quando ouvir ‘preciso amadurecer’, pergunte qual é a dúvida antes de se despedir",
        "Quantos clientes amadureceram a ideia e nunca mais responderam?", True),
    "2026-12-10": ("Nossa, pensei que fosse mais barato", None, [
        (0, "Consigo baixar um pouco", "Você mostrou que o preço tinha gordura antes de saber o que ele esperava"),
        (2, "É o preço de mercado", "Resposta defensiva, e o cliente continua sem entender o que está pagando"),
        (5, "Posso fazer uma versão mais simples", "Pode servir, mas você mudou a obra antes de entender o susto")],
        ("Pensou em quanto? Me conta que eu mostro de onde vem a diferença",
         "Você descobre a expectativa dele e explica o número em vez de cortar"),
        "O susto vem de não saber o que está dentro do número\n\nSusto com preço se resolve com explicação, "
        "não com desconto",
        "Antes de mexer no preço, pergunte em quanto o cliente pensou",
        "Qual foi a maior diferença entre o que o cliente esperava e o seu preço?", True),
    "2026-12-12": ("Começa agora e eu pago só quando terminar", None, [
        (0, "Pode ser, confio em você", "Você virou o banco da obra do cliente, sem juros e sem garantia"),
        (2, "Não trabalho assim", "Certo no limite, errado no jeito: fechou a porta sem oferecer saída"),
        (5, "Começo com metade adiantada", "Melhor, mas a outra metade do risco fica com você até o fim")],
        ("Começo com a entrada, e o resto vai por etapa entregue",
         "O cliente paga pelo que vê pronto, e você não financia a obra"),
        "Pagamento por etapa protege os dois lados\n\nEle não paga pelo que não viu, e você não trabalha "
        "sem receber",
        "Divida a obra em etapas e amarre cada pagamento a uma entrega",
        "Você já ficou sem receber depois de terminar uma obra?", True),
    "2026-12-13": ("Vou juntar todos os orçamentos e decidir", None, [
        (0, "Tranquilo, me avisa", "Você entregou a decisão a uma pilha de papel sem estar presente"),
        (2, "O nosso é o melhor, pode ter certeza", "Todas as empresas da pilha disseram a mesma coisa"),
        (5, "Qualquer dúvida, me chama", "Educado, mas ninguém chama para tirar dúvida, ele só compara preço")],
        ("Posso ligar quando você juntar todos, para tirar as dúvidas antes da decisão?",
         "Você garante um lugar na hora em que ele decide"),
        "Na pilha de orçamentos ganha o que o cliente entende, não o mais bonito\n\nQuem está presente na "
        "hora de decidir decide junto",
        "Peça para estar na conversa da decisão, com dia marcado",
        "Quantos orçamentos seus estão parados numa pilha agora?", True),
    "2026-12-14": ("Depois das festas a gente vê", None, [
        (0, "Boas festas, procuro você em janeiro", "Em janeiro ele volta com a cabeça em outros orçamentos"),
        (2, "Se fechar agora eu dou desconto", "Você pagou para antecipar uma decisão que ele já ia tomar"),
        (5, "Posso mandar a proposta atualizada em janeiro?", "Mantém a porta aberta, mas a obra fica sem data")],
        ("Fechado. Deixo a sua data de janeiro reservada se a gente assinar agora",
         "Você troca a pressa por uma vantagem real: a agenda garantida"),
        "Quem fecha em dezembro começa janeiro com a obra na agenda\n\nPara quem quer a obra pronta, a data "
        "reservada vale mais que desconto",
        "Ofereça a data reservada em troca da assinatura, não o preço menor",
        "Quantas obras da sua lista estão esperando passar as festas?", True),
    "2026-12-16": ("Vamos combinando no caminho", None, [
        (0, "Combinado, a gente se fala", "Tudo que não foi escrito vira briga na chegada"),
        (2, "Sem tudo fechado eu não começo", "Rígido demais: o cliente procura quem seja mais flexível"),
        (5, "Vamos, e qualquer mudança a gente conversa", "A conversa sem registro some na primeira discussão "
                                                          "de valor")],
        ("Vamos, e tudo que a gente combinar eu mando por escrito no mesmo dia",
         "Você aceita a flexibilidade e protege a margem"),
        "Mudança sem registro vira prejuízo sem dono\n\nUma mensagem escrita no mesmo dia resolve a "
        "discussão do fim da obra",
        "Toda mudança combinada na obra vira mensagem escrita no mesmo dia",
        "Quanto você já perdeu com mudança combinada só de boca?", True),
    "2026-12-17": ("Me liga semana que vem", None, [
        (0, "Ok, ligo sim", "Semana que vem sem dia marcado é nunca"),
        (2, "Posso ligar amanhã?", "Você ignorou o pedido e soou como pressão"),
        (5, "Que dia é melhor para você?", "Boa intenção, mas pergunta aberta devolve um ‘qualquer dia’")],
        ("Ligo. Terça ou quarta é melhor para você?", "Duas opções de data, e o cliente escolhe uma"),
        "Pergunta com duas opções tira o cliente do ‘vou ver’ e coloca uma data na agenda dos dois",
        "Nunca aceite ‘semana que vem’ sem sair com o dia marcado",
        "Quantos ‘me liga semana que vem’ estão sem data na sua agenda?", True),
    "2026-12-19": ("Já fechei, mas o outro está atrasando", None, [
        (0, "Eu avisei que ele não ia cumprir", "A alfinetada faz o cliente defender a escolha que fez"),
        (2, "Que pena, agora não dá mais", "Você fechou uma segunda chance que o próprio cliente abriu"),
        (5, "Se der errado, me procura", "Gentil, mas soa como torcida contra")],
        ("Se precisar de ajuda para destravar, eu estou aqui", "Postura de quem resolve, sem falar mal de ninguém"),
        "Quem não fala mal do concorrente vira a solução quando ele falha",
        "Quando o concorrente falhar, ofereça ajuda e nunca um ‘eu avisei’",
        "Quantas obras você já ganhou depois que o concorrente falhou?", True),
    "2026-12-20": (None, ("Dando nota para o que o vendedor faz quando o cliente", "pede desconto e some"), [
        (0, "Baixa o preço e manda a proposta de novo", "Ele sumiu esperando exatamente isso"),
        (2, "Manda ‘e aí, conseguiu ver?’ todo dia", "Cobrança sem novidade é fácil de ignorar"),
        (5, "Espera o cliente voltar", "Melhor que baixar sozinho, mas a venda esfria")],
        ("Retoma com uma condição nova trocada por fechamento",
         "Algo muda na proposta, e o cliente também precisa se mexer"),
        "Quem baixa sozinho ensina o cliente a sumir\n\nCondição nova só existe em troca de decisão",
        "Antes de retomar, escolha o que você oferece e o que pede em troca",
        "Quantos clientes sumiram depois de pedir desconto neste mês?", False),
    "2026-12-21": ("Me dá o mesmo desconto que você deu pro meu vizinho", None, [
        (0, "Dou sim, é justo", "Agora o desconto virou tabela para a rua inteira"),
        (2, "Não dei desconto para ninguém", "Se ele sabe que você deu, a confiança acabou ali"),
        (5, "Aquilo foi uma exceção", "Verdade, mas o cliente ouve ‘então abre uma exceção para mim’")],
        ("Cada obra tem a sua condição. Me conta o que pesa na sua que eu monto a melhor",
         "Você tira a comparação do vizinho e volta para a obra dele"),
        "Desconto dado em silêncio sempre volta falado\n\nCondição se troca por algo, nunca se copia",
        "Quando citarem o vizinho, pergunte o que pesa na obra de quem está na sua frente",
        "Algum cliente já usou o desconto de outro contra você?", True),
    "2026-12-23": ("Quero pagar só depois do décimo terceiro", None, [
        (0, "Tudo bem, a gente começa e você paga depois", "Você começa a obra financiando o cliente"),
        (2, "Então a gente conversa em janeiro", "Você empurrou a decisão para o mês em que ele recebe outras "
                                                 "propostas"),
        (5, "Posso parcelar no cartão", "Ajuda, mas não resolve para quem quer esperar o dinheiro entrar")],
        ("Reservo a sua data com um sinal pequeno agora, e o resto entra depois",
         "A decisão acontece hoje, e o pagamento acompanha o caixa dele"),
        "Dezembro trava a decisão, e quem tem proposta para isso fecha\n\nO sinal garante o compromisso sem "
        "pesar no bolso agora",
        "Tenha pronta uma condição de sinal para quem quer esperar o dinheiro entrar",
        "Quantas vendas você deixou para janeiro por causa do décimo terceiro?", True),
    "2026-12-24": ("Qual é o último preço?", None, [
        (0, "Para você eu faço um pouco a menos", "Você confessou que existia um preço antes do último"),
        (2, "Vou ver com o meu gerente", "Agora ele sabe que há mais e vai esperar"),
        (5, "Esse já é o último, não tem como", "Firme no preço, mas sem saída a conversa trava")],
        ("O último é esse. O que eu consigo mexer é o prazo ou a forma de pagamento",
         "Preço firme e uma saída que não toca na margem"),
        "Quem responde baixando ensina que existia um preço antes do último\n\nO seu primeiro preço tem de "
        "ser o preço de verdade",
        "Defina antes da conversa o que você pode mexer além do preço",
        "O seu primeiro preço é o preço de verdade?", True),
    "2026-12-26": (None, ("Dando nota para o que o vendedor faz quando", "perde uma venda e não sabe por quê"), [
        (0, "Deixa para lá e vai para a próxima", "Você vai perder a próxima pelo mesmo motivo"),
        (2, "Conclui que foi preço", "Chute confortável, e quase nunca é só preço"),
        (5, "Manda uma mensagem perguntando", "Melhor, mas texto escrito costuma receber resposta educada "
                                              "e vazia")],
        ("Liga e pergunta se foi preço, prazo, atendimento ou produto",
         "Opções claras facilitam a resposta sincera"),
        "O não explicado vale mais que o sim sem explicação\n\nCada motivo de perda é um ajuste para a "
        "próxima proposta",
        "Ligue para a última venda perdida e pergunte o motivo com as quatro opções",
        "Você sabe por que perdeu a sua última venda?", False),
    "2026-12-27": ("Fecho com quem mandar primeiro", None, [
        (0, "Mando agora mesmo", "Você virou a régua para os outros baixarem"),
        (2, "Mando hoje com desconto para garantir", "Pressa e desconto juntos: o pior leilão possível"),
        (5, "Mando amanhã, bem caprichado", "Bom, mas sem saber o que ele precisa você capricha no escuro")],
        ("E o que precisa ter nessa proposta para você fechar?", "Antes da velocidade, você pega o critério"),
        "Rapidez sem critério só coloca você na frente do leilão\n\nCom o critério na mão, a sua proposta "
        "responde ao que ele quer",
        "Antes de correr para mandar, pergunte o que a proposta precisa ter",
        "Você já mandou primeiro e perdeu para quem mandou depois?", True),
    "2026-12-28": ("Caro, hein?", None, [
        (0, "É que o material subiu muito", "Justificar custo coloca você na defensiva"),
        (2, "Consigo melhorar um pouco", "Ele só comentou, e você já baixou"),
        (5, "Qualidade tem preço", "Frase pronta que o cliente já ouviu de todo mundo")],
        ("Não é o mais barato, mas é o que você não vai precisar refazer", "Curto, seguro e sem justificar custo"),
        "Comentário solto de preço é teste\n\nQuem se explica demais perde, e quem responde curto mostra "
        "segurança",
        "Tenha uma frase curta pronta para o ‘caro, hein’ e não se explique além dela",
        "Qual é a sua resposta quando o cliente solta um ‘caro, hein’?", True),
    "2026-12-30": ("Quanto fica a parcela?", None, [
        (0, "Dá para fazer em várias vezes, fica leve", "Você vendeu financiamento antes de vender a obra"),
        (2, "Depende do valor total", "Verdade seca, e o cliente fica sem resposta"),
        (5, "Primeiro deixa eu mostrar o orçamento", "Caminho certo, mas sem dizer por que ele deve esperar")],
        ("Mostro a obra inteira primeiro, depois a gente acha a parcela que cabe",
         "Valor primeiro, parcela depois, e o cliente sabe que a parcela vem"),
        "Quem fala da parcela antes do valor do todo vende financiamento, não obra",
        "Quando perguntarem a parcela, prometa a resposta depois de mostrar a obra inteira",
        "Os seus clientes perguntam a parcela antes do valor?", True),
    "2026-12-31": ("Os orçamentos estão todos parecidos", None, [
        (0, "Então fecha com o mais barato", "Você entregou a venda no último dia do ano"),
        (2, "O nosso é melhor, confia", "Confiança se mostra, não se pede"),
        (5, "Posso dar um desconto para desempatar", "Desempatou, mas pagou com a margem")],
        ("Eles colocaram por escrito o prazo, a garantia e quem instala?",
         "A pergunta mostra a diferença que o papel escondeu"),
        "Se parecem iguais, você ainda não mostrou a diferença\n\nProposta que não fala da obra do cliente "
        "vira tabela",
        "Leia a sua proposta como cliente: ela mostra o prazo, a garantia e quem executa?",
        "A sua proposta é diferente das outras no papel?", True),
}

# --------------------------------------------------------------------------- formato C
# dia: (capa, destaque, (rótulo da regra, regra), rótulo 1, rótulo 2, aspas no título,
#       [(título, texto, resumo curto) x5], pergunta)
C = {
    "2026-12-08": ("5 coisas que precisam estar no seu orçamento", "para você não perder só por preço",
                   ("A REGRA ANTES DA LISTA", "Perder por preço quase sempre é perder por explicação\n\n"
                                              "O cliente compara o que enxerga no papel"),
                   "COLOQUE NO ORÇAMENTO", "COMO MOSTRAR", False, [
        ("O que está incluso", "Liste cada serviço da obra, da medição à limpeza final",
         "Cada serviço, do começo ao fim"),
        ("O prazo", "Data de início e data de entrega, não um prazo solto", "Início e entrega com data"),
        ("Quem executa", "Equipe própria ou terceirizada, e quem responde se der problema",
         "Quem faz e quem responde"),
        ("A garantia", "O que ela cobre, por quanto tempo e como o cliente aciona", "Cobertura, tempo e acionamento"),
        ("O que não está incluso", "O que fica por conta do cliente evita a surpresa que vira briga",
         "O que fica com o cliente")],
        "Qual desses itens falta no seu orçamento hoje?"),
    "2026-12-11": ("5 pedidos fora do padrão", "que você precisa deixar por escrito",
                   ("A REGRA ANTES DA LISTA", "Tudo que você aceita fora do padrão tem de estar escrito\n\n"
                                              "O que não está no papel vira problema no seu nome"),
                   "O CLIENTE PEDE", "VOCÊ ESCREVE", True, [
        ("Reaproveita o material antigo", "Que a peça reaproveitada fica sem garantia",
         "Peça antiga sem garantia"),
        ("Faz sem projeto", "Que as medidas foram passadas pelo cliente", "Medidas dadas pelo cliente"),
        ("Muda só esse detalhe", "A mudança e o novo valor, antes de executar", "Mudança e valor antes"),
        ("O material eu compro", "Que a qualidade do material é responsabilidade dele",
         "Material por conta dele"),
        ("Meu pedreiro termina", "Até onde vai o seu serviço e onde começa o dele", "Onde termina o seu serviço")],
        "Qual pedido fora do padrão você mais aceita sem escrever?"),
    "2026-12-15": ("5 perguntas para quando o cliente diz", "“A loja do bairro faz por menos”",
                   ("A REGRA ANTES DA LISTA", "A loja vende peça\n\nVocê vende a obra resolvida"),
                   "PERGUNTE", "O QUE A RESPOSTA MOSTRA", True, [
        ("Eles vão medir na obra?", "Quem não mede vende peça, e o erro de medida fica com o cliente",
         "Medição na obra"),
        ("Quem instala?", "Se ninguém instala, o preço dele ainda não está completo", "Instalação inclusa"),
        ("O que a garantia cobre?", "Garantia sem cobertura escrita é promessa", "Garantia por escrito"),
        ("Qual é o prazo de entrega?", "Preço menor com prazo solto costuma sair mais caro", "Prazo com data"),
        ("Posso ver o que eles mandaram?", "Comparar no papel tira a conversa do achismo", "Comparar no papel")],
        "Qual dessas perguntas você ainda não faz?"),
    "2026-12-18": ("5 coisas para fazer quando o seu orçamento", "chega primeiro",
                   ("A REGRA ANTES DA LISTA", "Ser o primeiro só é vantagem se você marcar o retorno"),
                   "FAÇA", "POR QUÊ", False, [
        ("Marque o retorno na hora", "Saia com dia e horário combinados para comparar juntos",
         "Dia e hora combinados"),
        ("Ensine o que comparar", "Entregue as perguntas que ele deve fazer aos outros",
         "Perguntas para os outros"),
        ("Mande um resumo escrito", "Três linhas com o que está incluso, o prazo e a garantia",
         "Incluso, prazo e garantia"),
        ("Não baixe o preço antes", "Desconto antecipado vira a régua para o concorrente",
         "Sem desconto antecipado"),
        ("Ligue no dia combinado", "Quem fala por último tem a chance de responder à dúvida que ficou",
         "Ligar no dia marcado")],
        "Você marca o retorno ou espera o cliente ligar?"),
    "2026-12-22": ("5 jeitos de entrar no projeto", "antes do concorrente",
                   ("A REGRA ANTES DA LISTA", "Esperar o projeto ficar pronto é deixar a obra para quem "
                                              "chegar antes\n\nQuem entra no projeto cedo sai com a obra"),
                   "FAÇA", "O QUE VOCÊ GANHA", False, [
        ("Peça o contato do arquiteto", "Combine com o cliente que você vai falar direto com ele",
         "Falar direto com o arquiteto"),
        ("Ofereça uma visita técnica", "Quem vê a obra antes sugere a solução antes", "Visita técnica"),
        ("Mande uma obra parecida", "Fotos de obra entregue ajudam o arquiteto a especificar",
         "Fotos de obra entregue"),
        ("Marque o acompanhamento", "Combine quando vocês voltam a falar, sem esperar o projeto",
         "Data para voltar a falar"),
        ("Ajuste a proposta junto", "A proposta que acompanha o projeto fica pronta junto com ele",
         "Proposta junto com o projeto")],
        "Você espera o projeto ou entra nele antes?"),
    "2026-12-25": ("5 pessoas que decidem a obra", "e o que cada uma quer ouvir",
                   ("A REGRA ANTES DA LISTA", "Fale com cada pessoa que decide na língua dela"),
                   "QUEM DECIDE", "O QUE QUER OUVIR", False, [
        ("O cliente", "Quanto custa, quando fica pronto e se vai dar dor de cabeça", "Custo, prazo e sossego"),
        ("O engenheiro", "Prazo, especificação técnica e encaixe no cronograma", "Técnica e cronograma"),
        ("O arquiteto", "Acabamento, detalhe e fidelidade ao projeto", "Acabamento e projeto"),
        ("Quem divide a conta em casa", "Segurança de que a decisão foi bem pensada", "Segurança na decisão"),
        ("O mestre de obras", "Como o material chega, onde descarrega e quem limpa depois",
         "Entrega, descarga e limpeza")],
        "Quem mais trava a sua venda: o engenheiro, o arquiteto ou quem divide a conta?"),
    "2026-12-29": ("5 perguntas que mostram ao cliente", "que a marca não é tanto faz",
                   ("A REGRA ANTES DA LISTA", "Tanto faz até o primeiro problema aparecer\n\n"
                                              "O cliente não sabe a diferença até você mostrar"),
                   "PERGUNTE", "O QUE ELA FAZ", True, [
        ("Se der problema daqui a um ano, quem resolve?", "Leva a conversa para a garantia, não para o preço",
         "Garantia, não preço"),
        ("Quem troca a peça se ela falhar?", "Mostra o custo de refazer, que ninguém coloca no orçamento",
         "O custo de refazer"),
        ("Quanto tempo você vai morar aí?", "Quem fica muitos anos paga a diferença uma vez e usa por muito "
                                             "tempo", "Tempo de uso"),
        ("Já teve problema com material barato?", "Quase todo cliente tem uma história, e ela vende por você",
         "A história do cliente"),
        ("Quer ver as duas lado a lado?", "Comparar na mão convence mais que qualquer argumento",
         "Comparar lado a lado")],
        "Qual pergunta você usa quando o cliente diz que tanto faz?"),
}


# Janeiro de 2027 (escrito em 07/12/2026): temas próprios, que valem também para os Reels das 09h20.
from conteudo_2027_01 import A as _A_JAN, C as _C_JAN  # noqa: E402

A.update(_A_JAN)
C.update(_C_JAN)

def legenda(partes: list[str], pergunta: str) -> str:
    return "\n\n".join(partes + [pergunta, CTA, BIO, TAGS])


def montar_a(dia: str, v) -> dict:
    fala, capa_alt, notas, (dez, dez_com), porque, amanha, pergunta, aspas = v
    if fala:
        capa = {"tipo": "capa", "texto": "Dando nota para o que o vendedor responde quando o cliente diz",
                "destaque": f"“{fala}”"}
        titulo = f"“{fala}”"
    else:
        capa = {"tipo": "capa", "texto": capa_alt[0], "destaque": capa_alt[1]}
        titulo = f"{capa_alt[0]} {capa_alt[1]}"
    blocos = [capa]
    for n, f, c in notas:
        blocos.append({"tipo": "nota", "nota": n, "fala": f, "comentario": c, "aspas": aspas})
    blocos.append({"tipo": "nota", "nota": 10, "fala": dez, "comentario": dez_com, "aspas": aspas})
    blocos.append({"tipo": "texto", "rotulo": "POR QUE É NOTA 10", "texto": porque})
    blocos.append({"tipo": "texto", "rotulo": "PARA USAR AMANHÃ", "texto": amanha})
    blocos.append({"tipo": "texto", "texto": f"{pergunta}\n\n{CTA_SLIDE}", "tam": 50})
    q = (lambda s: f"“{s}”") if aspas else (lambda s: s)
    partes = [f"{capa['texto']} {capa['destaque']}", "Dei nota para quatro respostas, da pior para a melhor"]
    partes += [f"Nota {n}: {q(f)}\n{c}" for n, f, c in notas]
    partes += [f"Nota 10: {q(dez)}\n{dez_com}", porque, f"Para usar amanhã: {amanha}"]
    return {"formato": "nota", "titulo": titulo, "blocos": blocos, "legenda": legenda(partes, pergunta)}


def montar_c(dia: str, v) -> dict:
    capa_txt, destaque, (r_rot, regra), rot1, rot2, aspas, itens, pergunta = v
    blocos = [{"tipo": "capa", "texto": capa_txt, "destaque": destaque},
              {"tipo": "texto", "rotulo": r_rot, "texto": regra, "tam": 56, "peso": 600}]
    for k, (t, x, _) in enumerate(itens, 1):
        blocos.append({"tipo": "item", "num": k, "titulo": t, "texto": x, "rotulo1": rot1, "rotulo2": rot2,
                       "aspas": aspas})
    blocos.append({"tipo": "resumo", "rotulo": "SALVE PARA CONSULTAR DEPOIS",
                   "linhas": [[t, r] for t, _, r in itens]})
    blocos.append({"tipo": "texto", "texto": f"{pergunta}\n\n{CTA_SLIDE}", "tam": 50})
    q = (lambda s: f"“{s}”") if aspas else (lambda s: s)
    partes = [f"{capa_txt} {destaque}", regra.replace("\n\n", "\n")]
    partes += [f"{k}. {q(t)}\n{x}" for k, (t, x, _) in enumerate(itens, 1)]
    partes += ["Salve para consultar antes da próxima negociação"]
    return {"formato": "lista", "titulo": f"{capa_txt} {destaque}", "blocos": blocos,
            "legenda": legenda(partes, pergunta)}


def texto_dos_blocos(blocos: list[dict]) -> list[str]:
    """Versão em texto de cada slide (para as conferências e o log)."""
    out = []
    for b in blocos:
        if b["tipo"] == "capa":
            out.append(f"{b['texto']} {b.get('destaque', '')}".strip())
        elif b["tipo"] == "nota":
            out.append(f"Nota {b['nota']}: {b['fala']}\n\n{b.get('comentario', '')}".strip())
        elif b["tipo"] == "item":
            out.append(f"{b['num']}. {b['titulo']}\n\n{b['texto']}")
        elif b["tipo"] == "resumo":
            out.append("\n".join(f"{t}: {r}" for t, r in b["linhas"]))
        else:
            out.append(b["texto"])
    return out


PROIBIDO = re.compile(r"[—–;]")


def conferir(c: dict) -> list[str]:
    erros = []
    for s in c["slides"] + [c["legenda"]]:
        if PROIBIDO.search(s):
            erros.append(f"travessão ou ponto e vírgula: {s[:60]!r}")
        for linha in s.split("\n"):
            if linha.rstrip().endswith(".") and not linha.rstrip().endswith("..."):
                erros.append(f"ponto final: {linha[:60]!r}")
            if re.match(r"^(E|Mas|Ou) ", linha.strip()):
                erros.append(f"frase começa com E/Mas/Ou: {linha[:60]!r}")
    if "RAIO X" not in c["slides"][-1]:
        erros.append("último slide sem RAIO X")
    return erros


def gerar() -> list[dict]:
    todos = []
    for dia in sorted(set(A) | set(C)):
        c = montar_a(dia, A[dia]) if dia in A else montar_c(dia, C[dia])
        d = date.fromisoformat(dia)
        c = {"dia": dia, "dow": DOW[d.weekday()], "hora": HORA, "n": 1, "publico": "compartilhar", **c,
             "capa_numero": []}
        c["slides"] = texto_dos_blocos(c["blocos"])
        # Teste de fundo (Diego, 07/12/2026): dia sim, dia não de 08 a 21/12, começando escuro.
        # Depois de 21/12 fica escuro até a decisão. Régua: salvos+compartilhamentos por mil alcançados.
        idx = (d - date(2026, 12, 8)).days
        c["tema"] = ("escuro", "claro")[idx % 2] if 0 <= idx <= 13 else "escuro"
        todos.append(c)
    return todos


def main() -> None:
    todos = gerar()
    ruins = {c["dia"]: conferir(c) for c in todos if conferir(c)}
    if ruins:
        raise SystemExit(json.dumps(ruins, ensure_ascii=False, indent=1))
    SAIDA.write_text(json.dumps(todos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    fmt = {}
    for c in todos:
        fmt[c["formato"]] = fmt.get(c["formato"], 0) + 1
    print(f"{len(todos)} carrosséis gravados em {SAIDA.name}: {fmt}")


if __name__ == "__main__":
    main()

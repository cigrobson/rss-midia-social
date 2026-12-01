import json, sys
POST_ANTES = """27% das prefeituras brasileiras usaram inteligência artificial nos 12 meses anteriores à TIC Governo 2025, do Cetic.br. Nos órgãos públicos estaduais, o índice chega a 58%.

A pesquisa ouviu, por telefone, 3.253 prefeituras e 576 órgãos federais e estaduais entre julho de 2025 e abril de 2026. O porte pesa muito: usaram IA 85% das cidades com mais de 500 mil habitantes e 22% das que têm até 10 mil.

Mas o dado que mais chama atenção é outro. 31% das prefeituras já têm iniciativas de IA generativa em processos internos, enquanto apenas 14% oferecem curso ou treinamento sobre essas ferramentas e 10% têm guia, manual ou diretrizes de uso. Nos órgãos estaduais, os números são 56%, 44% e 30%. A falta de capacitação foi citada como barreira por 40% das prefeituras — seguida de prioridade de governo (36%), necessidade ou interesse (35%), dados (35%) e custos (34%).

Ressalva: os percentuais são declarados pelos gestores e não medem a qualidade nem o resultado do uso. A divulgação não traz recorte por estado.

Para quem gere uma prefeitura, uma secretaria ou a formação de servidores:
1. Publicar diretrizes de uso de IA generativa, com regras para dados pessoais e revisão humana.
2. Formar servidores a partir das tarefas que já fazem com IA.
3. Organizar os dados antes de contratar soluções.

Na sua prefeitura ou órgão, o que existe hoje: curso, diretriz de uso ou nenhum dos dois?

O vídeo completo está no YouTube (youtube.com/@cigrobson) e os resumos visuais no Instagram @robsonss_digital.

Fonte: Cetic.br/NIC.br, TIC Governo 2025 (divulgada em 23/07/2026).
#inteligenciaartificial #gestaopublica #prefeituras #servidorpublico #iagenerativa"""
POST = """27% das prefeituras brasileiras usaram inteligência artificial nos 12 meses anteriores à TIC Governo 2025, do Cetic.br. Nos órgãos públicos estaduais, a proporção é de 58%.

O Cetic.br entrevistou por telefone, entre julho de 2025 e abril de 2026, 3.253 prefeituras e 576 órgãos federais e estaduais. Usaram IA 85% das cidades com mais de 500 mil habitantes e 22% das que têm até 10 mil.

Na IA generativa, 31% das prefeituras têm iniciativas em processos internos, 14% oferecem curso ou treinamento sobre essas ferramentas e 10% têm guia, manual ou diretrizes de uso. Nos órgãos estaduais, 56% usam IA generativa em processos internos, 44% promovem cursos e 30% oferecem orientações de uso. A falta de capacitação foi citada como barreira por 40% das prefeituras; depois vêm a falta de prioridade de governo (36%), a ausência de necessidade ou interesse (35%), a disponibilidade e qualidade dos dados (35%) e os custos elevados (34%).

Ressalva: os percentuais são declarados pelos gestores entrevistados e não medem a qualidade nem o resultado do uso. A divulgação também não traz recorte por estado.

Três medidas para quem gere uma prefeitura, uma secretaria ou a formação de servidores:
1. Publicar diretrizes de uso de IA generativa, com regras para dados pessoais e revisão humana.
2. Formar servidores a partir das tarefas que eles já fazem com IA.
3. Organizar os dados da administração antes de contratar soluções.

Na sua prefeitura ou no seu órgão, já existe curso sobre IA generativa, diretriz de uso, as duas coisas ou nenhuma?

Vídeo completo no YouTube: youtube.com/@cigrobson. Resumos visuais no Instagram @robsonss_digital.

Fonte: Cetic.br/NIC.br, TIC Governo 2025 (divulgada em 23/07/2026).
#inteligenciaartificial #gestaopublica #prefeituras #servidorpublico #iagenerativa"""
POST_PAD = [
 "§3 frase de efeito: \"O porte pesa muito\"",
 "§4 frase que só prepara o ponto: \"Mas o dado que mais chama atenção é outro.\"",
 "§1 contraste para dar peso: \"enquanto apenas 14%\"",
 "§8 travessão: \"40% das prefeituras — seguida de\"",
 "Rótulos encurtados que mudavam o sentido (passo 3): \"prioridade de governo\", \"necessidade ou interesse\", \"dados\" → \"falta de prioridade de governo\", \"ausência de necessidade ou interesse\", \"disponibilidade e qualidade dos dados\"",
 "Números sem o que medem: \"os números são 56%, 44% e 30%\" (cada um ganhou o indicador da fonte)",
 "Vago (§9 fraco): \"o índice chega a 58%\" → \"a proporção é de 58%\"",
 "Pergunta genérica no fechamento: reescrita com as opções concretas",
]
CAPA_ANTES = "27% das prefeituras usaram IA. Só 10% têm diretrizes de uso de IA generativa."
LAM_ANTES = [
 ["A pesquisa", "A TIC Governo 2025, do Cetic.br, ouviu por telefone <b>3.253 prefeituras</b> e 576 órgãos federais e estaduais, entre julho de 2025 e abril de 2026."],
 ["O porte faz a diferença", "Usaram IA <b>85%</b> das cidades com mais de 500 mil habitantes e 81% das capitais. Nos municípios com até 10 mil habitantes, só 22%."],
 ["IA generativa nas prefeituras", "<b>31%</b> têm iniciativas em processos internos e 17% já usam em serviços ao público."],
 ["O descompasso", "<b>14%</b> das prefeituras oferecem curso ou treinamento sobre IA generativa e 10% têm guia, manual ou diretrizes de uso. Nos órgãos estaduais: 44% e 30%."],
 ["Barreiras citadas pelas prefeituras", "Capacitação: <b>40%</b>. Prioridade de governo: 36%. Necessidade ou interesse: 35%. Dados: 35%. Custos: 34%."],
 ["Limites dos dados", "Percentuais declarados pelos gestores. Não medem qualidade nem resultado do uso. Sem recorte por estado."],
 ["Hora de agir", "1. Publicar diretrizes de uso de IA generativa.<br>2. Formar servidores com tarefas reais.<br>3. <b>Organizar os dados</b> antes de contratar."],
]
CAPA = "27% das prefeituras brasileiras usaram IA; 10% têm guia ou diretrizes de uso de IA generativa"
LAM = [
 ["A pesquisa", "A TIC Governo 2025, do Cetic.br, entrevistou por telefone <b>3.253 prefeituras</b> e 576 órgãos federais e estaduais, entre julho de 2025 e abril de 2026."],
 ["Uso de IA por porte do município", "Usaram IA <b>85%</b> das cidades com mais de 500 mil habitantes e 81% das capitais. Nos municípios com até 10 mil habitantes, a proporção foi de 22%."],
 ["IA generativa nas prefeituras", "<b>31%</b> têm iniciativas em processos internos e 17% já usam essas ferramentas em serviços ao público."],
 ["Formação e regras de uso", "<b>14%</b> das prefeituras oferecem curso ou treinamento sobre IA generativa e 10% têm guia, manual ou diretrizes de uso. Nos órgãos estaduais, 44% promovem cursos e 30% oferecem orientações de uso."],
 ["Barreiras citadas pelas prefeituras", "Falta de capacitação: <b>40%</b>. Não é prioridade de governo: 36%. Ausência de necessidade ou interesse: 35%. Disponibilidade e qualidade dos dados: 35%. Custos elevados: 34%."],
 ["Limites dos dados", "Os percentuais são declarados pelos gestores entrevistados e não medem a qualidade nem o resultado do uso. A divulgação não traz recorte por estado."],
 ["Três medidas para começar", "1. Publicar diretrizes de uso de IA generativa, com regras para dados pessoais e revisão humana.<br>2. Formar servidores a partir das tarefas que eles já fazem com IA.<br>3. Organizar os dados da administração antes de contratar soluções."],
]
LAM_PAD = [
 "§1 ênfase com \"Só\" na capa e em \"só 22%\"",
 "§3 títulos-tese: \"O porte faz a diferença\", \"Hora de agir\"",
 "§13 inflação: título \"O descompasso\"",
 "Rótulos encurtados que mudavam o sentido (passo 3): \"Capacitação: 40%\", \"Dados: 35%\" e outros",
 "§2 frases sem verbo em sequência na lâmina de limites",
 "Números sem o indicador: \"Nos órgãos estaduais: 44% e 30%\"",
 "§19 negrito decorativo: \"<b>Organizar os dados</b>\"",
]
IMG_ANTES = "27% das prefeituras usaram IA | Só 10% têm diretrizes de IA generativa | TIC Governo 2025 · Cetic.br"
IMG = "27% das prefeituras usaram IA | 10% têm guia ou diretrizes de uso de IA generativa | TIC Governo 2025, Cetic.br · coleta jul/2025 a abr/2026"
IMG_PAD = ["§1 ênfase com \"Só\"", "Faltava o período de coleta (regra de atualidade)"]

if __name__ == "__main__":
    for s in [POST, CAPA, IMG] + [x for l in LAM for x in l]:
        assert "—" not in s and "–" not in s
    post = {"categoria": "IA nas organizações", "fonte_curta": "Cetic.br, TIC Governo 2025", "capa_numero": "27%", "capa_titulo": CAPA, "laminas": LAM}
    json.dump(post, open("post_linkedin.json", "w"), ensure_ascii=False)
    open("linkedin.txt", "w").write(POST + "\n")
    print(len(POST), "caracteres")

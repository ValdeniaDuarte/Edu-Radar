
# -*- coding: utf-8 -*-
"""
EDU RADAR 2.0
Configuração central do projeto.

Este arquivo organiza:
- Fontes de notícias e oportunidades educacionais.
- Categorias de classificação.
- Palavras-chave de inclusão.
- Palavras-chave de exclusão.
- Identificação de gratuidade, bolsas e modalidades.
- Parâmetros de retenção e histórico.

Importante:
As fontes são preservadas da versão anterior.
A classificação automática será utilizada pelo novo fetch_news.py.
"""

# ============================================================
# 1. FONTES DE INFORMAÇÃO
# ============================================================

FONTES = [
    {
        "nome": "Na Prática",
        "confianca": "confirmada",
        "candidatas": [
            "https://www.napratica.org.br/feed/",
        ],
    },
    {
        "nome": "PEBSP",
        "confianca": "alta",
        "candidatas": [
            "https://www.pebsp.com/feed/",
        ],
    },
    {
        "nome": "Intercarreira",
        "confianca": "não confirmada",
        "candidatas": [
            "https://www.intercarreira.com.br/feed/",
            "https://intercarreira.com.br/feed/",
        ],
    },
    {
        "nome": "InfoEducação",
        "confianca": "não confirmada",
        "candidatas": [
            "https://www.infoeducacao.com.br/feed/",
            "https://infoeducacao.com.br/feed/",
        ],
    },
    {
        "nome": "CIEE",
        "confianca": "não confirmada",
        "candidatas": [
            "https://www.ciee.org.br/feed/",
            "https://www.ciee.org.br/portal/feed/",
        ],
    },
    {
        "nome": "IFRS",
        "confianca": "não confirmada",
        "candidatas": [
            "https://ifrs.edu.br/feed/",
            "https://www.ifrs.edu.br/feed/",
        ],
    },
    {
        "nome": "IFMG",
        "confianca": "não confirmada",
        "candidatas": [
            "https://www.ifmg.edu.br/feed/",
            "https://ifmg.edu.br/feed/",
        ],
    },
    {
        "nome": "CPG Click Petróleo e Gás",
        "confianca": "alta",
        "candidatas": [
            "https://clickpetroleoegas.com.br/feed/",
        ],
    },
    {
        "nome": "CNN Brasil",
        "confianca": "não confirmada - exige filtro rigoroso",
        "candidatas": [
            "https://www.cnnbrasil.com.br/feed/",
        ],
    },
    {
        "nome": "Estudar Fora",
        "confianca": "alta",
        "candidatas": [
            "https://www.estudarfora.org.br/feed/",
        ],
    },
    {
        "nome": "Hora Brasil",
        "confianca": "confirmada",
        "candidatas": [
            "https://www.horabrasil.com.br/feed/",
        ],
    },
    {
        "nome": "MEC",
        "confianca": "não confirmada",
        "candidatas": [
            "https://www.gov.br/mec/pt-br/assuntos/noticias/RSS",
            "https://www.gov.br/mec/pt-br/assuntos/noticias/site-feed",
        ],
    },
]


# ============================================================
# 2. CATEGORIAS PRINCIPAIS
# ============================================================

CATEGORIAS = [
    "Graduação",
    "Pós-graduação",
    "Técnico",
    "Tecnólogo",
    "Mestrado",
    "Doutorado",
    "Cursos livres e profissionalizantes",
    "Bolsas de estudo",
    "Auxílios estudantis",
    "Incentivos educacionais",
    "Outras oportunidades educacionais",
]


# ============================================================
# 3. REGRAS DE CLASSIFICAÇÃO
# ============================================================

# A ordem é importante.
# Categorias mais específicas devem ser verificadas primeiro.

REGRAS_CATEGORIAS = {
    "Mestrado": [
        "mestrado",
        "mestrado profissional",
        "mestrado acadêmico",
        "mestrado academico",
    ],

    "Doutorado": [
        "doutorado",
        "doutorado acadêmico",
        "doutorado academico",
        "doutorado profissional",
        "pós-doutorado",
        "pos-doutorado",
    ],

    "Pós-graduação": [
        "pós-graduação",
        "pos-graduacao",
        "pós graduação",
        "especialização",
        "especializacao",
        "lato sensu",
        "stricto sensu",
        "mba",
        "residência multiprofissional",
        "residencia multiprofissional",
    ],

    "Técnico": [
        "curso técnico",
        "cursos técnicos",
        "curso tecnico",
        "cursos tecnicos",
        "ensino técnico",
        "ensino tecnico",
        "educação profissional técnica",
        "educacao profissional tecnica",
        "formação técnica",
        "formacao tecnica",
    ],

    "Tecnólogo": [
        "tecnólogo",
        "tecnologo",
        "curso superior de tecnologia",
        "cursos superiores de tecnologia",
        "graduação tecnológica",
        "graduacao tecnologica",
    ],

    "Graduação": [
        "graduação",
        "graduacao",
        "curso superior",
        "cursos superiores",
        "bacharelado",
        "licenciatura",
        "vestibular",
        "sisu",
        "universidade aberta do brasil",
    ],

    "Bolsas de estudo": [
        "bolsa de estudo",
        "bolsas de estudo",
        "bolsa de estudos",
        "bolsas de estudos",
        "bolsa integral",
        "bolsa parcial",
        "bolsa internacional",
        "bolsas internacionais",
        "bolsa de pesquisa",
        "bolsas de pesquisa",
    ],

    "Auxílios estudantis": [
        "auxílio estudantil",
        "auxilio estudantil",
        "auxílios estudantis",
        "auxilios estudantis",
        "assistência estudantil",
        "assistencia estudantil",
        "auxílio permanência",
        "auxilio permanencia",
        "auxílio moradia",
        "auxilio moradia",
        "auxílio alimentação",
        "auxilio alimentacao",
    ],

    "Incentivos educacionais": [
        "incentivo educacional",
        "incentivos educacionais",
        "programa de incentivo à educação",
        "programa de incentivo a educacao",
        "programa de acesso à educação",
        "programa de acesso a educacao",
        "financiamento estudantil",
        "fundo de financiamento estudantil",
    ],

    "Cursos livres e profissionalizantes": [
        "curso gratuito",
        "cursos gratuitos",
        "curso profissionalizante",
        "cursos profissionalizantes",
        "qualificação profissional",
        "qualificacao profissional",
        "formação profissional",
        "formacao profissional",
        "curso de capacitação",
        "curso de capacitacao",
        "capacitação profissional",
        "capacitacao profissional",
        "curso de extensão",
        "curso de extensao",
    ],
}


# ============================================================
# 4. PALAVRAS-CHAVE FORTES
# ============================================================

# Uma ocorrência destas expressões pode ser suficiente
# para identificar conteúdo educacional.

PALAVRAS_FORTES = [
    "vaga para curso",
    "vagas para curso",
    "vagas para cursos",
    "vagas em cursos",
    "graduação",
    "graduacao",
    "pós-graduação",
    "pos-graduacao",
    "pós graduação",
    "especialização",
    "especializacao",
    "mestrado",
    "doutorado",
    "mba",
    "bacharelado",
    "licenciatura",
    "curso técnico",
    "curso tecnico",
    "cursos técnicos",
    "cursos tecnicos",
    "curso tecnólogo",
    "curso tecnologo",
    "curso superior de tecnologia",
    "curso gratuito",
    "cursos gratuitos",
    "curso gratuita",
    "cursos ead",
    "curso ead",
    "curso a distância",
    "cursos a distância",
    "bolsa de estudo",
    "bolsas de estudo",
    "bolsa de estudos",
    "bolsas de estudos",
    "bolsa integral",
    "bolsa parcial",
    "auxílio estudantil",
    "auxilio estudantil",
    "assistência estudantil",
    "assistencia estudantil",
    "processo seletivo para ingresso",
    "inscrições para cursos",
    "inscricoes para cursos",
]


# ============================================================
# 5. PALAVRAS-CHAVE FRACAS
# ============================================================

# São expressões ambíguas.
# Precisam aparecer junto com algum termo de reforço educacional.

PALAVRAS_FRACAS = [
    "bolsa",
    "bolsas",
    "edital",
    "editais",
    "ead",
    "gratuito",
    "gratuita",
    "gratuitos",
    "gratuitas",
    "online",
    "remoto",
    "a distância",
    "a distancia",
    "inscrições",
    "inscricoes",
    "matrícula",
    "matricula",
    "vagas",
    "seleção",
    "selecao",
]


# ============================================================
# 6. PALAVRAS DE REFORÇO EDUCACIONAL
# ============================================================

PALAVRAS_REFORCO = [
    "curso",
    "cursos",
    "faculdade",
    "universidade",
    "instituto federal",
    "instituição de ensino",
    "instituicao de ensino",
    "aluno",
    "alunos",
    "estudante",
    "estudantes",
    "matrícula",
    "matriculas",
    "matrículas",
    "aula",
    "aulas",
    "graduação",
    "graduacao",
    "professor",
    "professores",
    "ensino",
    "educação",
    "educacao",
    "formação",
    "formacao",
    "acadêmico",
    "academico",
    "universitário",
    "universitario",
    "escolar",
    "escola",
    "campus",
    "pós-graduação",
    "pos-graduacao",
    "qualificação",
    "qualificacao",
]


# ============================================================
# 7. PALAVRAS DE EXCLUSÃO
# ============================================================

# Excluir oportunidades de emprego.
# Evitar termos isolados e genéricos que possam eliminar
# notícias educacionais legítimas.

PALAVRAS_EXCLUIR = [
    "vaga de emprego",
    "vagas de emprego",
    "oportunidade de emprego",
    "oportunidades de emprego",
    "oferta de emprego",
    "ofertas de emprego",
    "contratação imediata",
    "contratacao imediata",
    "recrutamento e seleção",
    "recrutamento e selecao",
    "processo seletivo para contratação",
    "processo seletivo para contratacao",
    "carteira assinada",
    "bolsa de valores",
    "ibovespa",
    "pregão da bolsa",
    "pregao da bolsa",
    "edital de licitação",
    "edital de licitacao",
    "licitação",
    "licitacao",
    "pregão eletrônico",
    "pregao eletronico",
]


# ============================================================
# 8. IDENTIFICAÇÃO DE GRATUIDADE
# ============================================================

PALAVRAS_GRATUIDADE = [
    "gratuito",
    "gratuita",
    "gratuitos",
    "gratuitas",
    "100% gratuito",
    "100% gratuita",
    "sem mensalidade",
    "sem custo",
    "gratuitamente",
    "inscrição gratuita",
    "inscricao gratuita",
    "curso grátis",
    "curso gratis",
    "cursos grátis",
    "cursos gratis",
]


# ============================================================
# 9. IDENTIFICAÇÃO DE BOLSAS
# ============================================================

PALAVRAS_BOLSA = [
    "bolsa",
    "bolsas",
    "bolsa integral",
    "bolsa parcial",
    "bolsa de estudo",
    "bolsas de estudo",
    "bolsa de pesquisa",
    "bolsa de intercâmbio",
    "bolsa de intercambio",
    "auxílio financeiro",
    "auxilio financeiro",
]


# ============================================================
# 10. IDENTIFICAÇÃO DE MODALIDADE
# ============================================================

REGRAS_MODALIDADE = {
    "EAD": [
        "ead",
        "a distância",
        "a distancia",
        "educação a distância",
        "educacao a distancia",
        "ensino a distância",
        "ensino a distancia",
        "online",
        "on-line",
    ],

    "Presencial": [
        "presencial",
        "aulas presenciais",
        "ensino presencial",
    ],

    "Híbrido": [
        "híbrido",
        "hibrido",
        "semipresencial",
        "semipresenciais",
    ],
}


# ============================================================
# 11. IDENTIFICAÇÃO INTERNACIONAL
# ============================================================

PALAVRAS_INTERNACIONAL = [
    "bolsa no exterior",
    "bolsas no exterior",
    "estudar no exterior",
    "estudos no exterior",
    "universidade estrangeira",
    "universidades estrangeiras",
    "intercâmbio",
    "intercambio",
    "internacional",
    "internacionais",
    "estudantes internacionais",
    "universidade europeia",
    "universidades europeias",
    "universidade americana",
    "universidades americanas",
    "universidade canadense",
    "universidades canadenses",
    "universidade estrangeira",
    "programa internacional",
    "programas internacionais",
]


# ============================================================
# 12. CONFIGURAÇÕES DE ARMAZENAMENTO
# ============================================================

# Período padrão de consulta do histórico.
DIAS_HISTORICO = 90

# Janela de oportunidades recentes.
# O novo coletor utilizará este parâmetro para organizar
# a página principal e o arquivo histórico.
DIAS_RETENCAO = 90

# Limite de segurança para evitar arquivos excessivamente grandes.
# O novo coletor deverá preservar os registros históricos,
# sem descartar oportunidades apenas por ultrapassarem 90 dias.
LIMITE_NOTICIAS_ATUAIS = 500

# Intervalo entre consultas às fontes, em segundos.
INTERVALO_ENTRE_FONTES = 1

# Tempo máximo de espera para cada requisição.
TIMEOUT_SEGUNDOS = 20


# ============================================================
# 13. CONFIGURAÇÕES GERAIS
# ============================================================

IDIOMA = "pt-BR"

PAIS_PADRAO = "Brasil"

NOME_PROJETO = "Edu Radar"

VERSAO_PROJETO = "2.0"

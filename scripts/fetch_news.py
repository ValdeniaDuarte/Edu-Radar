
# -*- coding: utf-8 -*-
"""
EDU RADAR 2.0
Coleta, classificação e organização de oportunidades educacionais.

Arquivos gerados:
- data/noticias.json: oportunidades dos últimos 90 dias.
- data/historico.json: oportunidades anteriores, preservadas para consulta.
- data/ultimo_log.txt: relatório da execução.
"""

import json
import re
import sys
import time
import html
import unicodedata
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

import feedparser
import requests

from config import (
    FONTES,
    PALAVRAS_FORTES,
    PALAVRAS_FRACAS,
    PALAVRAS_REFORCO,
    PALAVRAS_EXCLUIR,
    PALAVRAS_GRATUIDADE,
    PALAVRAS_BOLSA,
    PALAVRAS_INTERNACIONAL,
    REGRAS_CATEGORIAS,
    REGRAS_MODALIDADE,
    DIAS_RETENCAO,
    INTERVALO_ENTRE_FONTES,
    TIMEOUT_SEGUNDOS,
    LIMITE_NOTICIAS_ATUAIS,
)

ROOT = Path(__file__).resolve().parent.parent
PASTA_DADOS = ROOT / "data"

ARQUIVO_ATUAIS = PASTA_DADOS / "noticias.json"
ARQUIVO_HISTORICO = PASTA_DADOS / "historico.json"
ARQUIVO_LOG = PASTA_DADOS / "ultimo_log.txt"

AGORA = datetime.now(timezone.utc)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; EduRadarBot/2.0; "
        "+https://github.com/ValdeniaDuarte/Edu-Radar)"
    )
}

PARAMETROS_RASTREAMENTO = {
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
}


# ============================================================
# 1. REGISTRO DE LOG
# ============================================================

LINHAS_LOG = []


def log(mensagem):
    print(mensagem)
    LINHAS_LOG.append(mensagem)


# ============================================================
# 2. LIMPEZA E NORMALIZAÇÃO DE TEXTO
# ============================================================

class ExtratorTexto(HTMLParser):
    """Remove tags HTML e preserva somente o texto."""

    def __init__(self):
        super().__init__()
        self.partes = []
        self.ignorar = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.ignorar += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.ignorar:
            self.ignorar -= 1

    def handle_data(self, data):
        if not self.ignorar:
            self.partes.append(data)

    def texto(self):
        return " ".join(self.partes)


def limpar_html(valor):
    if not valor:
        return ""

    parser = ExtratorTexto()

    try:
        parser.feed(str(valor))
        texto = parser.texto()
    except Exception:
        texto = str(valor)

    texto = html.unescape(texto)
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def normalizar_texto(texto):
    texto = limpar_html(texto).lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )
    return texto


def contem_expressao(texto, expressao):
    texto_normalizado = normalizar_texto(texto)
    expressao_normalizada = normalizar_texto(expressao)

    if not expressao_normalizada:
        return False

    padrao = r"(?<!\w)" + re.escape(expressao_normalizada) + r"(?!\w)"
    return re.search(padrao, texto_normalizado) is not None


# ============================================================
# 3. FILTRO DE OPORTUNIDADES EDUCACIONAIS
# ============================================================

def bate_filtro(texto):
    texto = normalizar_texto(texto)

    # Exclusões específicas prevalecem sobre as inclusões.
    if any(contem_expressao(texto, palavra) for palavra in PALAVRAS_EXCLUIR):
        return False

    # Termos educacionais fortes.
    if any(contem_expressao(texto, palavra) for palavra in PALAVRAS_FORTES):
        return True

    # Termos genéricos precisam de reforço educacional.
    tem_fraca = any(
        contem_expressao(texto, palavra)
        for palavra in PALAVRAS_FRACAS
    )

    tem_reforco = any(
        contem_expressao(texto, palavra)
        for palavra in PALAVRAS_REFORCO
    )

    return tem_fraca and tem_reforco


# ============================================================
# 4. CLASSIFICAÇÃO AUTOMÁTICA
# ============================================================

def identificar_categoria(texto):
    texto = normalizar_texto(texto)

    for categoria, palavras in REGRAS_CATEGORIAS.items():
        for palavra in palavras:
            if contem_expressao(texto, palavra):
                return categoria

    return "Outras oportunidades educacionais"


def identificar_modalidade(texto):
    texto = normalizar_texto(texto)

    # Híbrido é verificado primeiro para evitar classificação
    # incorreta quando o texto também menciona aulas presenciais.
    ordem = ["Híbrido", "EAD", "Presencial"]

    for modalidade in ordem:
        palavras = REGRAS_MODALIDADE.get(modalidade, [])

        if any(contem_expressao(texto, palavra) for palavra in palavras):
            return modalidade

    return "Não informada"


def identificar_gratuidade(texto):
    return any(
        contem_expressao(texto, palavra)
        for palavra in PALAVRAS_GRATUIDADE
    )


def identificar_bolsa(texto):
    return any(
        contem_expressao(texto, palavra)
        for palavra in PALAVRAS_BOLSA
    )


def identificar_internacional(texto):
    return any(
        contem_expressao(texto, palavra)
        for palavra in PALAVRAS_INTERNACIONAL
    )


# ============================================================
# 5. TRATAMENTO DE DATAS
# ============================================================

def converter_data(valor):
    if not valor:
        return None

    if isinstance(valor, datetime):
        data = valor
    else:
        texto = str(valor).strip()

        try:
            data = datetime.fromisoformat(texto.replace("Z", "+00:00"))
        except ValueError:
            try:
                data = parsedate_to_datetime(texto)
            except (TypeError, ValueError, OverflowError):
                return None

    if data.tzinfo is None:
        data = data.replace(tzinfo=timezone.utc)

    return data.astimezone(timezone.utc)


def data_da_entrada(entry):
    """Tenta obter a data estruturada do RSS antes do texto."""

    for campo in ("published_parsed", "updated_parsed", "created_parsed"):
        valor = entry.get(campo)

        if valor:
            try:
                data = datetime.fromtimestamp(
                    time.mktime(valor),
                    tz=timezone.utc,
                )
                return data
            except (TypeError, ValueError, OverflowError, OSError):
                pass

    for campo in ("published", "updated", "created", "date"):
        data = converter_data(entry.get(campo))

        if data:
            return data

    return None


# ============================================================
# 6. TRATAMENTO DE LINKS E DUPLICATAS
# ============================================================

def normalizar_link(link):
    if not link:
        return ""

    link = html.unescape(str(link).strip())

    partes = urlsplit(link)

    if partes.scheme not in ("http", "https") or not partes.netloc:
        return ""

    parametros = [
        (chave, valor)
        for chave, valor in parse_qsl(partes.query, keep_blank_values=True)
        if chave.lower() not in PARAMETROS_RASTREAMENTO
        and not chave.lower().startswith("utm_")
    ]

    caminho = partes.path.rstrip("/") or "/"

    return urlunsplit((
        partes.scheme.lower(),
        partes.netloc.lower(),
        caminho,
        urlencode(parametros),
        "",
    ))


# ============================================================
# 7. BUSCA DOS FEEDS
# ============================================================

def buscar_feed(candidatas, nome_fonte):
    for url in candidatas:
        try:
            resposta = requests.get(
                url,
                headers=HEADERS,
                timeout=TIMEOUT_SEGUNDOS,
            )

            if resposta.status_code != 200:
                log(f"  [AVISO] {nome_fonte}: HTTP {resposta.status_code}")
                continue

            feed = feedparser.parse(resposta.content)

            if feed.entries:
                return url, feed

            log(f"  [AVISO] {nome_fonte}: feed sem itens.")

        except requests.RequestException as erro:
            log(f"  [ERRO] {nome_fonte}: {erro}")

    return None, None


def processar_fonte(fonte):
    nome = fonte["nome"]

    log(f"\n=== Fonte: {nome} ===")

    url_usada, feed = buscar_feed(
        fonte.get("candidatas", []),
        nome,
    )

    if not feed:
        log(f"  [FALHOU] Não foi possível acessar {nome}.")
        return []

    log(f"  [OK] {url_usada} — {len(feed.entries)} itens encontrados.")

    oportunidades = []

    for entry in feed.entries:
        titulo = limpar_html(entry.get("title", ""))
        resumo_original = (
            entry.get("summary", "")
            or entry.get("description", "")
            or ""
        )
        resumo = limpar_html(resumo_original)

        if not titulo:
            continue

        texto_completo = f"{titulo} {resumo}"

        if not bate_filtro(texto_completo):
            continue

        link = normalizar_link(entry.get("link", ""))

        if not link:
            continue

        data_publicacao = data_da_entrada(entry)

        if data_publicacao:
            publicado_iso = data_publicacao.isoformat()
            publicado_original = publicado_iso
        else:
            publicado_iso = ""
            publicado_original = ""

        oportunidade = {
            "titulo": titulo[:300],
            "resumo": resumo[:600],
            "link": link,
            "fonte": nome,
            "publicado": publicado_original,
            "publicado_iso": publicado_iso,
            "categoria": identificar_categoria(texto_completo),
            "modalidade": identificar_modalidade(texto_completo),
            "gratuito": identificar_gratuidade(texto_completo),
            "tem_bolsa": identificar_bolsa(texto_completo),
            "internacional": identificar_internacional(texto_completo),
        }

        oportunidades.append(oportunidade)

    log(f"  -> {len(oportunidades)} oportunidades aprovadas no filtro.")

    return oportunidades


# ============================================================
# 8. LEITURA DOS ARQUIVOS EXISTENTES
# ============================================================

def carregar_arquivo(caminho):
    if not caminho.exists():
        return []

    try:
        with caminho.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        if isinstance(dados, list):
            return dados

        if isinstance(dados, dict):
            return dados.get("noticias", [])

    except (json.JSONDecodeError, OSError) as erro:
        log(f"[AVISO] Não foi possível ler {caminho.name}: {erro}")

    return []


def enriquecer_registro(item):
    """Completa registros antigos com os campos da versão 2.0."""

    item = dict(item)

    item["titulo"] = limpar_html(item.get("titulo", ""))
    item["resumo"] = limpar_html(item.get("resumo", ""))
    item["link"] = normalizar_link(item.get("link", ""))

    data = converter_data(
        item.get("publicado_iso")
        or item.get("publicado")
    )

    item["publicado_iso"] = data.isoformat() if data else ""

    if not item.get("publicado"):
        item["publicado"] = item["publicado_iso"]

    texto = f"{item['titulo']} {item['resumo']}"

    item["categoria"] = (
        item.get("categoria")
        or identificar_categoria(texto)
    )

    item["modalidade"] = (
        item.get("modalidade")
        or identificar_modalidade(texto)
    )

    if "gratuito" not in item:
        item["gratuito"] = identificar_gratuidade(texto)

    if "tem_bolsa" not in item:
        item["tem_bolsa"] = identificar_bolsa(texto)

    if "internacional" not in item:
        item["internacional"] = identificar_internacional(texto)

    return item


# ============================================================
# 9. UNIÃO E ORGANIZAÇÃO DO ACERVO
# ============================================================

def juntar_sem_duplicatas(*listas):
    """
    Junta os registros sem repetir links.
    Registros mais recentes têm prioridade sobre os antigos.
    """

    encontrados = {}

    for lista in listas:
        for registro in lista:
            if not isinstance(registro, dict):
                continue

            item = enriquecer_registro(registro)
            link = item.get("link", "")

            if not link:
                continue

            if link not in encontrados:
                encontrados[link] = item
            else:
                # Mantém os dados mais completos disponíveis.
                atual = encontrados[link]

                for chave, valor in item.items():
                    if valor not in (None, "", False):
                        atual[chave] = valor

    resultado = list(encontrados.values())

    def chave_ordenacao(item):
        data = converter_data(item.get("publicado_iso"))
        return data or datetime.min.replace(tzinfo=timezone.utc)

    resultado.sort(key=chave_ordenacao, reverse=True)

    return resultado


def separar_atual_e_historico(oportunidades):
    limite = AGORA - timedelta(days=DIAS_RETENCAO)

    atuais = []
    historico = []

    for item in oportunidades:
        data = converter_data(item.get("publicado_iso"))

        # Registros sem data são preservados na página principal
        # para não desaparecerem por falta de informação no RSS.
        if data is None or data >= limite:
            atuais.append(item)
        else:
            historico.append(item)

    return atuais, historico


# ============================================================
# 10. GRAVAÇÃO DOS ARQUIVOS
# ============================================================

def salvar_json(caminho, oportunidades):
    caminho.parent.mkdir(parents=True, exist_ok=True)

    dados = {
        "atualizado_em": AGORA.isoformat(),
        "total": len(oportunidades),
        "noticias": oportunidades,
    }

    arquivo_temporario = caminho.with_suffix(".tmp")

    with arquivo_temporario.open("w", encoding="utf-8") as arquivo:
        json.dump(
            dados,
            arquivo,
            ensure_ascii=False,
            indent=2,
        )

    arquivo_temporario.replace(caminho)


# ============================================================
# 11. EXECUÇÃO PRINCIPAL
# ============================================================

def main():
    log("=" * 55)
    log("EDU RADAR 2.0 — INÍCIO DA ATUALIZAÇÃO")
    log(f"Data: {AGORA.isoformat()}")
    log("=" * 55)

    novas_oportunidades = []

    for indice, fonte in enumerate(FONTES):
        novas_oportunidades.extend(processar_fonte(fonte))

        if indice < len(FONTES) - 1:
            time.sleep(INTERVALO_ENTRE_FONTES)

    log("\nCarregando acervo existente...")

    atuais_existentes = carregar_arquivo(ARQUIVO_ATUAIS)
    historico_existente = carregar_arquivo(ARQUIVO_HISTORICO)

    log(f"Atuais existentes: {len(atuais_existentes)}")
    log(f"Histórico existente: {len(historico_existente)}")
    log(f"Novas oportunidades encontradas: {len(novas_oportunidades)}")

    acervo_completo = juntar_sem_duplicatas(
        novas_oportunidades,
        atuais_existentes,
        historico_existente,
    )

    atuais, historico = separar_atual_e_historico(acervo_completo)

    # Limite de segurança somente para a página principal.
    # O histórico completo continua preservado.
    atuais = atuais[:LIMITE_NOTICIAS_ATUAIS]

    salvar_json(ARQUIVO_ATUAIS, atuais)
    salvar_json(ARQUIVO_HISTORICO, historico)

    log("\n" + "=" * 55)
    log("RESULTADO DA ATUALIZAÇÃO")
    log(f"Oportunidades na página principal: {len(atuais)}")
    log(f"Oportunidades no histórico: {len(historico)}")
    log(f"Total preservado no acervo: {len(atuais) + len(historico)}")
    log("=" * 55)

    PASTA_DADOS.mkdir(parents=True, exist_ok=True)

    with ARQUIVO_LOG.open("w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(LINHAS_LOG))


if __name__ == "__main__":
    try:
        main()
    except Exception as erro:
        log(f"\n[ERRO FATAL] {type(erro).__name__}: {erro}")

        PASTA_DADOS.mkdir(parents=True, exist_ok=True)

        with ARQUIVO_LOG.open("w", encoding="utf-8") as arquivo:
            arquivo.write("\n".join(LINHAS_LOG))

        raise

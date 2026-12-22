"""Validação de URLs e extração de características do host.

Usado no treino e no app. Nada aqui acessa a rede.
"""
import ipaddress
import math
import re
from collections import Counter
from urllib.parse import urlsplit

import tldextract

# Usa a lista de sufixos que vem no pacote: sem download e sem cache em disco.
_extrair_dominio = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)

# Reconhece plataformas onde qualquer um cria um endereço, ex.: github.io
_extrair_privado = tldextract.TLDExtract(
    suffix_list_urls=(), cache_dir=None, include_psl_private_domains=True
)

PALAVRAS_SUSPEITAS = (
    "login", "signin", "secure", "verify", "account", "update",
    "confirm", "bank", "wallet", "support", "pay",
)

_TEM_ESQUEMA = re.compile(r"^[a-z][a-z0-9+.\-]*://", re.IGNORECASE)


class URLInvalida(ValueError):
    """Mensagem pronta para mostrar ao usuário."""


def _eh_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        # IP escrito como um único número, ex.: 3232235777
        return host.isascii() and host.isdigit()


def obter_host(url: str) -> str:
    """Valida a URL e devolve o host em minúsculas."""
    texto = (url or "").strip()
    if not texto:
        raise URLInvalida("Digite uma URL.")
    if any(c.isspace() for c in texto):
        raise URLInvalida("A URL não pode conter espaços.")
    if not _TEM_ESQUEMA.match(texto):
        texto = "http://" + texto

    try:
        partes = urlsplit(texto)
        host = partes.hostname
        partes.port  # gera ValueError se a porta for inválida
    except ValueError:
        raise URLInvalida("URL mal formada.") from None

    if partes.scheme not in ("http", "https"):
        raise URLInvalida("Use um endereço http ou https.")
    host = (host or "").rstrip(".")
    if not host:
        raise URLInvalida("A URL não tem um domínio.")
    if _eh_ip(host):
        return host

    rotulos = host.split(".")
    rotulos_ok = all(
        0 < len(r) <= 63 and all(c.isalnum() or c in "-_" for c in r)
        for r in rotulos
    )
    if len(rotulos) < 2 or len(host) > 253 or not rotulos_ok:
        raise URLInvalida("Domínio inválido.")
    return host


def dominio_registrado(url: str) -> str:
    """Domínio principal, para agrupar a divisão entre treino e teste."""
    host = obter_host(url)
    if _eh_ip(host):
        return host
    ext = _extrair_dominio(host)
    return f"{ext.domain}.{ext.suffix}" if ext.suffix else host


def _entropia(texto: str) -> float:
    """Quanto maior, mais variados (aleatórios) são os caracteres."""
    total = len(texto)
    return -sum(n / total * math.log2(n / total) for n in Counter(texto).values())


def host_normalizado(url: str) -> str:
    """Host validado, sem "www.", para o modelo não aprender o atalho do PhiUSIIL."""
    return obter_host(url).removeprefix("www.")


def extrair_caracteristicas(url: str) -> dict[str, float]:
    host = host_normalizado(url)
    ip = _eh_ip(host)
    ext = None if ip else _extrair_dominio(host)
    subdominios = ext.subdomain.split(".") if ext and ext.subdomain else []
    digitos = sum(c.isdigit() for c in host)

    return {
        "tamanho_host": len(host),
        "qtd_pontos": host.count("."),
        "qtd_hifens": host.count("-"),
        "qtd_digitos": digitos,
        "proporcao_digitos": digitos / len(host),
        "qtd_subdominios": len(subdominios),
        "tamanho_sufixo": len(ext.suffix) if ext else 0,
        "eh_ip": int(ip),
        "tem_punycode_ou_unicode": int("xn--" in host or not host.isascii()),
        "entropia_host": _entropia(host),
        "maior_rotulo": max(len(r) for r in host.split(".")),
        "qtd_palavras_suspeitas": sum(p in host for p in PALAVRAS_SUSPEITAS),
        "hospedagem_compartilhada": int(not ip and _extrair_privado(host).is_private),
    }
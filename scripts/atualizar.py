#!/usr/bin/env python3
"""Baixa a aba MUSICBR da planilha (CSV público) e gera data/musicbr.json.

Formato do JSON (compacto, para o navegador carregar rápido):
  {
    "atualizado": "2026-11-25T18:00:00Z",
    "colunas": ["id", "estilo", "letra", "artista", "ano", "disco", "musicas"],
    "discos": [[...], ...]      # na ordem da planilha (última linha = inserção mais recente)
  }

O id de cada disco é um hash curto de estilo|artista|ano|disco, para o link
do disco continuar o mesmo mesmo que linhas sejam apagadas ou reordenadas.
"""
import csv
import hashlib
import unicodedata
import io
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

PLANILHA = "1EnyOWiXYubgVPIHIgeGVZLnyxVsi5-eNJQmNxyDH7V0"
ABA_GID = "1366612687"  # MUSICBR
URL = f"https://docs.google.com/spreadsheets/d/{PLANILHA}/export?format=csv&gid={ABA_GID}"

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "data", "musicbr.json")


def baixar() -> str:
    req = urllib.request.Request(URL, headers={"User-Agent": "brmusic-atualizar"})
    with urllib.request.urlopen(req, timeout=120) as r:
        if "text/csv" not in r.headers.get("Content-Type", ""):
            sys.exit("A planilha não veio em CSV: ela precisa estar com 'Qualquer pessoa com o link: Leitor'.")
        return r.read().decode("utf-8")


def inteiro(v: str):
    v = (v or "").strip()
    return int(v) if v.isdigit() else None


def chave(estilo, artista, ano, disco):
    return tuple(unicodedata.normalize("NFC", str(x or "")).lower() for x in (estilo, artista, ano, disco))


def main():
    texto = baixar()
    linhas = list(csv.reader(io.StringIO(texto)))
    cab, dados = linhas[0], linhas[1:]
    esperado = ["Estilo", "Letra", "Nome do Artista", "Ano", "Nome do Disco", "Número de Músicas"]
    if [c.strip() for c in cab[:6]] != esperado:
        sys.exit(f"Cabeçalho inesperado na aba MUSICBR: {cab[:6]}")

    # Ids já publicados, por nome composto (NFC): se só a forma dos acentos mudou na planilha (NFD → NFC),
    # o disco continua com o mesmo id e não perde músicas, durações, playlists e links.
    try:
        with open(SAIDA, encoding="utf-8") as f:
            antigos = json.load(f)["discos"]
    except (FileNotFoundError, json.JSONDecodeError):
        antigos = []
    publicados = {}
    for a in antigos:
        publicados.setdefault(chave(a[1], a[3], a[4], a[5]), []).append(a[0])

    preparados = []
    for l in dados:
        l = (l + [""] * 6)[:6]
        estilo, letra, artista, ano, disco, n = (c.strip() for c in l)
        if not artista and not disco:
            continue
        base = hashlib.sha1(f"{estilo}|{artista}|{ano}|{disco}".lower().encode()).hexdigest()[:8]
        # o Mac grava acentos separados da letra (NFD); a planilha mistura as duas formas e o mesmo artista
        # aparecia duas vezes no site. Os nomes vão compostos (NFC).
        estilo, letra, artista, disco = (unicodedata.normalize("NFC", x) for x in (estilo, letra, artista, disco))
        fila = publicados.get(chave(estilo, artista, inteiro(ano), disco))
        did = fila.pop(0) if fila else None
        preparados.append((did, base, [estilo, letra, artista, inteiro(ano), disco, inteiro(n)]))

    # os discos novos recebem um id que nenhum outro usa
    usados = {did for did, _, _ in preparados if did}
    discos = []
    for did, base, campos in preparados:
        if not did:
            did, k = base, 1
            while did in usados:
                k += 1
                did = f"{base}-{k}"
            usados.add(did)
        discos.append([did, *campos])

    novo = {"colunas": ["id", "estilo", "letra", "artista", "ano", "disco", "musicas"], "discos": discos}

    # Só troca a data se os discos mudaram (evita commit vazio todo dia).
    try:
        with open(SAIDA, encoding="utf-8") as f:
            antigo = json.load(f)
        if antigo.get("discos") == discos:
            print(f"Sem mudanças ({len(discos)} discos).")
            return
    except (FileNotFoundError, json.JSONDecodeError):
        pass

    novo = {"atualizado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), **novo}
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(novo, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(f"{len(discos)} discos gravados em data/musicbr.json")


if __name__ == "__main__":
    main()

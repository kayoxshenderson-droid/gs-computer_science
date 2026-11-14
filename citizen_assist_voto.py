#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citizen Assist AI — Módulo de Decisão Lógica (Computer Science · GS26_2)
=========================================================================
Situação de atendimento: ORIENTAÇÃO SOBRE A OBRIGATORIEDADE DO
ALISTAMENTO ELEITORAL E DO VOTO (Constituição Federal, art. 14, §§ 1º e 2º).

Variáveis de entrada (valores na DATA DA ELEIÇÃO):
    A = 1 -> tem 18 anos ou mais         | A = 0 -> tem 16 ou 17 anos
    B = 1 -> tem 70 anos ou mais         | B = 0 -> tem menos de 70 anos
    C = 1 -> é alfabetizado(a)           | C = 0 -> é analfabeto(a)
    D = 1 -> é conscrito(a) em serviço   | D = 0 -> não está em serviço
             militar obrigatório         |          militar obrigatório

Saídas (exatamente uma vale 1 para toda entrada válida):
    O = voto OBRIGATÓRIO   -> O = A·B'·C·D'
    F = voto FACULTATIVO   -> F = A'D' + BD' + C'D' = D'(A' + B + C') = (D + A·B'·C)'
    I = alistamento IMPEDIDO (conscrito durante o serviço militar) -> I = D

Combinação impossível (don't care): A = 0 e B = 1 (ter 70+ anos sem ter 18+).

Uso:
    python citizen_assist_voto.py              -> menu interativo
    python citizen_assist_voto.py --bits 1010  -> avalia A B C D diretamente
    python citizen_assist_voto.py --testar     -> valida as 16 combinações

Sem dependências externas (Python 3.8+). Nenhum dado pessoal é armazenado.
"""

import sys

VERSAO = "1.0 — 14/11/2026"

AVISO = (
    "AVISO: o Citizen Assist AI é um protótipo acadêmico. NÃO é canal oficial da\n"
    "Justiça Eleitoral, não consulta cadastro, não confirma situação de título e\n"
    "não concede nem nega direitos. Confirme sempre no TSE (www.tse.jus.br) ou no\n"
    "cartório eleitoral. Nenhum dado pessoal é solicitado ou armazenado."
)

FONTES = [
    "Constituição Federal de 1988, art. 14, §§ 1º e 2º — "
    "https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm "
    "(consulta: 14/11/2026)",
    "TSE — 'Eleitor em Dia: com qual idade posso tirar o título?' (mar/2026) — "
    "https://www.tse.jus.br/comunicacao/noticias/2026/Marco/eleitor-em-dia-com-qual-idade-posso-tirar-o-titulo "
    "(consulta: 14/11/2026)",
    "TRE-SP — 'O voto é obrigatório para todos? Veja quem deve votar e quem tem "
    "o direito facultativo' (23/04/2026) — https://www.tre-sp.jus.br/comunicacao/noticias/2026/Abril/"
    "o-voto-e-obrigatorio-para-todos-veja-quem-deve-votar-e-quem-tem-o-direito-facultativo "
    "(consulta: 14/11/2026)",
]

LIMITACOES = [
    "Considera apenas cidadãos brasileiros (estrangeiros não podem se alistar — CF, art. 14, § 2º).",
    "Considera apenas quem terá 16 anos ou mais na data da eleição.",
    "Não trata perda/suspensão de direitos políticos (CF, art. 15), título cancelado,",
    "  multas, transferência de domicílio nem prazos de fechamento do cadastro.",
    "Não verifica a veracidade das respostas: a orientação depende do que for informado.",
]


class EntradaInvalida(ValueError):
    """Entrada fora do domínio do módulo (valor não binário ou combinação impossível)."""


# ---------------------------------------------------------------------------
# 1) REGRA ORIGINAL — tradução direta do texto da Constituição (if/else)
# ---------------------------------------------------------------------------
def regra_original(a, b, c, d):
    """Aplica literalmente o art. 14 da CF. Retorna 'O', 'F' ou 'I'."""
    if a == 0 and b == 1:
        raise EntradaInvalida("Combinação impossível: 70+ anos sem ter 18+ anos.")
    if d == 1:                      # § 2º: conscrito não pode se alistar
        return "I"
    if a == 0:                      # § 1º, II, c: 16 e 17 anos
        return "F"
    if b == 1:                      # § 1º, II, b: maiores de 70 anos
        return "F"
    if c == 0:                      # § 1º, II, a: analfabetos
        return "F"
    return "O"                      # § 1º, I: maiores de 18 anos (regra geral)


# ---------------------------------------------------------------------------
# 2) FORMA CANÔNICA — soma de mintermos (sem simplificação)
#    F = Σm(0, 2, 8, 12, 14)   O = Σm(10)   I = Σm(1, 3, 9, 11, 13, 15)
#    don't care: d(4, 5, 6, 7)
# ---------------------------------------------------------------------------
def n(x):
    return 1 - x


def canonica(a, b, c, d):
    F = ((n(a) & n(b) & n(c) & n(d)) | (n(a) & n(b) & c & n(d)) |
         (a & n(b) & n(c) & n(d)) | (a & b & n(c) & n(d)) | (a & b & c & n(d)))
    O = a & n(b) & c & n(d)
    I = ((n(a) & n(b) & n(c) & d) | (n(a) & n(b) & c & d) | (a & n(b) & n(c) & d) |
         (a & n(b) & c & d) | (a & b & n(c) & d) | (a & b & c & d))
    return F, O, I


# ---------------------------------------------------------------------------
# 3) LÓGICA SIMPLIFICADA (Karnaugh + De Morgan) — usada pelo assistente
# ---------------------------------------------------------------------------
def simplificada(a, b, c, d):
    x = a & n(b) & c            # termo compartilhado X = A·B'·C
    F = n(d | x)                # F = (D + A·B'·C)'   -> 1 porta NOR
    O = x & n(d)                # O = A·B'·C·D'
    I = d                       # I = D
    return F, O, I


def validar_bit(valor, nome):
    """Converte '0'/'1' (str ou int) em int; levanta EntradaInvalida caso contrário."""
    s = str(valor).strip()
    if s not in ("0", "1"):
        raise EntradaInvalida(f"Variável {nome} deve ser 0 ou 1 (recebido: {valor!r}).")
    return int(s)


def decidir(a, b, c, d):
    """Ponto de entrada do módulo: valida e devolve a orientação ('O', 'F' ou 'I')."""
    a, b, c, d = (validar_bit(v, k) for v, k in zip((a, b, c, d), "ABCD"))
    if a == 0 and b == 1:
        raise EntradaInvalida(
            "Combinação impossível (A=0 e B=1): quem tem 70 anos ou mais também tem "
            "18 anos ou mais. Revise as respostas.")
    F, O, I = simplificada(a, b, c, d)
    return {(0, 1, 0): "O", (1, 0, 0): "F", (0, 0, 1): "I"}[(F, O, I)]


MENSAGENS = {
    "O": ("VOTO OBRIGATÓRIO",
          "Pelas informações dadas, o alistamento eleitoral e o voto são OBRIGATÓRIOS\n"
          "para você (CF, art. 14, § 1º, I). Se não puder votar, é preciso justificar a\n"
          "ausência. Confira sua situação no app e-Título ou em www.tse.jus.br."),
    "F": ("VOTO FACULTATIVO",
          "Pelas informações dadas, o alistamento e o voto são FACULTATIVOS para você\n"
          "(CF, art. 14, § 1º, II). Você pode votar se quiser, mas não é obrigado(a)."),
    "I": ("ALISTAMENTO IMPEDIDO NESTE PERÍODO",
          "Conscritos NÃO podem se alistar como eleitores durante o serviço militar\n"
          "obrigatório (CF, art. 14, § 2º). Após o término do serviço, procure a Justiça\n"
          "Eleitoral para regularizar sua situação."),
}


def explicar_motivo(a, b, c, d):
    if d:
        return "você informou que está em serviço militar obrigatório (conscrito)"
    if not a:
        return "você terá 16 ou 17 anos na data da eleição"
    if b:
        return "você terá 70 anos ou mais na data da eleição"
    if not c:
        return "você informou que não sabe ler e escrever"
    return "você terá entre 18 e 69 anos, é alfabetizado(a) e não é conscrito(a)"


def formatar_resposta(a, b, c, d):
    cod = decidir(a, b, c, d)
    titulo, texto = MENSAGENS[cod]
    F, O, I = simplificada(a, b, c, d)
    linhas = [
        "=" * 70,
        f" ORIENTAÇÃO: {titulo}",
        "=" * 70,
        f" Entradas: A={a} B={b} C={c} D={d}   ->   Saídas: O={O} F={F} I={I}",
        f" Motivo: {explicar_motivo(a, b, c, d)}.",
        "",
        texto,
        "",
        " Fonte: Constituição Federal, art. 14 (planalto.gov.br) — consulta 14/11/2026.",
        "-" * 70,
        AVISO,
        "=" * 70,
    ]
    return "\n".join(linhas)


# ---------------------------------------------------------------------------
# Interface de texto
# ---------------------------------------------------------------------------
SIM = {"s", "sim", "1", "y", "yes"}
NAO = {"n", "nao", "não", "0", "no"}


class Saida(Exception):
    pass


def perguntar_sn(pergunta, entrada=input, saida=print, tentativas=3):
    for _ in range(tentativas):
        resp = entrada(f"{pergunta} [s/n] > ").strip().lower()
        if resp in ("sair", "q", "exit"):
            raise Saida()
        if resp in SIM:
            return 1
        if resp in NAO:
            return 0
        saida(f"  ⚠ Resposta inválida: '{resp}'. Digite 's' para sim, 'n' para não "
              "ou 'sair'.")
    raise EntradaInvalida("Número máximo de tentativas atingido.")


def modo_guiado(entrada=input, saida=print):
    saida("\n— Questionário guiado (responda pensando na DATA DA ELEIÇÃO) —")
    if not perguntar_sn("Você é brasileiro(a) (nato ou naturalizado)?", entrada, saida):
        saida("\nEstrangeiros não podem se alistar como eleitores (CF, art. 14, § 2º).\n"
              "Este módulo atende apenas cidadãos brasileiros.\n")
        return None
    if not perguntar_sn("Você terá pelo menos 16 anos na data da eleição?", entrada, saida):
        saida("\nFora do escopo: só pode votar quem tiver 16 anos na data da eleição.\n"
              "O TSE permite pedir o título a partir dos 15 anos, mas o voto só vale\n"
              "a partir dos 16. Consulte www.tse.jus.br.\n")
        return None
    a = perguntar_sn("Você terá 18 anos ou mais?", entrada, saida)
    # Se A=0, B é necessariamente 0 — evita a combinação impossível
    b = perguntar_sn("Você terá 70 anos ou mais?", entrada, saida) if a else 0
    c = perguntar_sn("Você sabe ler e escrever?", entrada, saida)
    d = perguntar_sn("Você está prestando serviço militar obrigatório (conscrito) agora?",
                     entrada, saida)
    saida("\n" + formatar_resposta(a, b, c, d) + "\n")
    return (a, b, c, d)


def modo_bits(texto):
    s = texto.replace(" ", "").replace(",", "")
    if len(s) != 4:
        raise EntradaInvalida(f"Informe exatamente 4 bits na ordem A B C D (recebido: {texto!r}).")
    a, b, c, d = (validar_bit(ch, k) for ch, k in zip(s, "ABCD"))
    return formatar_resposta(a, b, c, d)


# ---------------------------------------------------------------------------
# Validação: 16 combinações  (regra original × canônica × simplificada × execução)
# ---------------------------------------------------------------------------
def testar(saida=print):
    saida("VALIDAÇÃO — todas as 16 combinações de A B C D")
    saida("m  | A B C D | Regra | Canônica F O I | Simplif. F O I | Execução | OK")
    saida("---+---------+-------+----------------+----------------+----------+----")
    falhas = 0
    validos = 0
    for m in range(16):
        a, b, c, d = (m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1
        try:
            regra = regra_original(a, b, c, d)
        except EntradaInvalida:
            regra = "X"
        can = canonica(a, b, c, d)
        sim = simplificada(a, b, c, d)
        try:
            exe = decidir(a, b, c, d)
        except EntradaInvalida:
            exe = "INVÁLIDA"
        if regra == "X":
            ok = exe == "INVÁLIDA"          # don't care deve ser rejeitado
        else:
            esperado = {"F": (1, 0, 0), "O": (0, 1, 0), "I": (0, 0, 1)}[regra]
            ok = (can == esperado and sim == esperado and exe == regra
                  and sum(sim) == 1)
            validos += 1
        falhas += 0 if ok else 1
        saida(f"{m:<2} | {a} {b} {c} {d} |   {regra}   |     {can[0]} {can[1]} {can[2]}      |"
              f"     {sim[0]} {sim[1]} {sim[2]}      | {exe:<8} | {'✔' if ok else '✘'}")
    # entradas inválidas de formato
    casos_invalidos = ["2", "a", "", " ", "-1", "10", "sim"]
    rejeitadas = 0
    for v in casos_invalidos:
        try:
            decidir(v, 0, 1, 0)
        except EntradaInvalida:
            rejeitadas += 1
    for txt in ["101", "10101", "1a10", "0110"]:
        try:
            modo_bits(txt)
        except EntradaInvalida:
            rejeitadas += 1
    total_inv = len(casos_invalidos) + 4
    saida("-" * 74)
    saida(f"Combinações válidas testadas: {validos}/12 | don't care rejeitadas: 4/4")
    saida(f"Entradas malformadas rejeitadas: {rejeitadas}/{total_inv}")
    resultado = falhas == 0 and rejeitadas == total_inv
    saida("RESULTADO: " + ("TODOS OS TESTES PASSARAM ✔" if resultado else f"{falhas} FALHA(S) ✘"))
    return resultado


def menu():
    print("=" * 70)
    print(" CITIZEN ASSIST AI — Orientação sobre o voto (módulo Computer Science)")
    print(f" versão {VERSAO}")
    print("=" * 70)
    print(AVISO)
    while True:
        print("\n[1] Questionário guiado   [2] Informar bits A B C D   [3] Validar 16 combinações")
        print("[4] Fontes e limitações    [0] Sair")
        op = input("Opção > ").strip()
        try:
            if op == "1":
                modo_guiado()
            elif op == "2":
                print("A=18+ anos | B=70+ anos | C=alfabetizado | D=conscrito  (ex.: 1010)")
                print("\n" + modo_bits(input("Bits A B C D > ")) + "\n")
            elif op == "3":
                testar()
            elif op == "4":
                print("\nFONTES:")
                for f in FONTES:
                    print(" •", f)
                print("\nLIMITAÇÕES:")
                for l in LIMITACOES:
                    print(" •", l)
            elif op in ("0", "sair"):
                print("Até logo!")
                return
            else:
                print(f"⚠ Opção inválida: '{op}'. Escolha 0, 1, 2, 3 ou 4.")
        except EntradaInvalida as e:
            print(f"⚠ Entrada inválida: {e}")
        except Saida:
            print("Questionário cancelado.")
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrado.")
            return


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        menu()
    elif args[0] == "--testar":
        sys.exit(0 if testar() else 1)
    elif args[0] == "--bits" and len(args) >= 2:
        try:
            print(modo_bits(" ".join(args[1:])))
        except EntradaInvalida as e:
            print(f"⚠ Entrada inválida: {e}")
            sys.exit(2)
    else:
        print(__doc__)

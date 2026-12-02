from decimal import Decimal, ROUND_HALF_UP


def _arred(x: Decimal) -> int:
    return int(x.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def calcular_resultado_2t_v21(dados_1t: dict, comparecimento_2t: int) -> dict:
    lula_1t = dados_1t["lula"]
    flavio_1t = dados_1t["flavio"]
    terceira_via_1t = dados_1t["terceira_via"]
    brancos_1t = dados_1t["brancos"]
    nulos_1t = dados_1t["nulos"]

    c_1t = lula_1t + flavio_1t + terceira_via_1t + brancos_1t + nulos_1t

    c_2t = comparecimento_2t
    r = min(Decimal(1), Decimal(c_2t) / Decimal(c_1t))
    lula_ret = _arred(Decimal(lula_1t) * r)
    flavio_ret = _arred(Decimal(flavio_1t) * r)
    
    novos = max(c_2t - c_1t, 0)
    antigo = max(c_2t - lula_ret - flavio_ret - novos, 0)
    
    k_flavio = Decimal(1) - Decimal(flavio_ret) / Decimal(c_2t)
    
    u = k_flavio - Decimal(1) / 2
    
    k = (k_flavio + Decimal(1) / 2) / 2 - u * u / 2
    
    k_nov = max(Decimal(lula_1t) / Decimal(lula_1t + flavio_1t), k)

    pool = antigo + novos
    d = terceira_via_1t + brancos_1t + nulos_1t
    escala = Decimal(c_2t) / Decimal(c_1t)
    nao_absorvido = (Decimal(1) - k) * Decimal(pool)

    def _bn_calculado(x1: int) -> int:
        if d <= 0 or x1 <= 0:
            return 0
        a_x = Decimal(x1) * escala
        b_x = nao_absorvido * Decimal(x1) / Decimal(d)
        return _arred((a_x * b_x).sqrt())

    b_2t = _bn_calculado(brancos_1t)
    n_2t = _bn_calculado(nulos_1t)
    votos_lula_2t = lula_ret + _arred(Decimal(antigo) * k + Decimal(novos) * k_nov)
    votos_flavio_2t = c_2t - votos_lula_2t - b_2t - n_2t
    votos_validos_2t = votos_lula_2t + votos_flavio_2t

    return {
        "versao": "V3-parabolica",
        "retencao": float(r),
        "k_ant": float(k),
        "k_nov": float(k_nov),
        "lula_retido": lula_ret,
        "flavio_retido": flavio_ret,
        "novos": novos,
        "antigo": antigo,
        "ganho_lula_2t": votos_lula_2t - lula_1t,
        "votos_lula_2t": votos_lula_2t,
        "ganho_flavio_2t": votos_flavio_2t - flavio_1t,
        "votos_flavio_2t": votos_flavio_2t,
        "brancos_2t": b_2t,
        "nulos_2t": n_2t,
        "brancos_nulos_2t": b_2t + n_2t,
        "pct_validos_lula_2t": round(votos_lula_2t / votos_validos_2t * 100, 2) if votos_validos_2t > 0 else None,
        "pct_validos_flavio_2t": round(votos_flavio_2t / votos_validos_2t * 100, 2) if votos_validos_2t > 0 else None,
        "fechamento_urna": votos_lula_2t + votos_flavio_2t + b_2t + n_2t,
    }


def _fmt(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def imprimir_resumo(dados_1t: dict, comparecimento_2t: int) -> None:
    r = calcular_resultado_2t_v21(dados_1t, comparecimento_2t)
    linhas = [
        ("Lula", r["votos_lula_2t"]),
        ("Flávio", r["votos_flavio_2t"]),
        ("Brancos/Nulos", r["brancos_nulos_2t"]),
    ]
    larg = max(len(_fmt(v)) for _, v in linhas + [("", comparecimento_2t)])
    print("-" * (18 + larg))
    print("Resultado 2º turno")
    print("-" * (18 + larg))
    for nome, v in linhas:
        print(f"{nome:<14}{_fmt(v):>{larg + 4}}")
    print("-" * (18 + larg))


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 7:
        sys.exit("uso: viravoto.py LULA1 FLAVIO1 TERCEIRA_VIA1 BRANCOS1 NULOS1 COMPARECIMENTO2")
    l1, f1, t1, b1, n1, c2 = map(int, sys.argv[1:])
    imprimir_resumo({"lula": l1, "flavio": f1, "terceira_via": t1, "brancos": b1, "nulos": n1}, c2)

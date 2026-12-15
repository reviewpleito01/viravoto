from decimal import Decimal, ROUND_HALF_UP


def _arred(x: Decimal) -> int:
    return int(x.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


# fração dos brancos e nulos do 1T (parte "antigo") que vai a Lula;
Q_BN = Decimal("0.65")


def calcular_resultado_2t_v21(dados_1t: dict, comparecimento_2t: int) -> dict:
    lula_1t = dados_1t["lula"]  # votos de Lula no 1T
    flavio_1t = dados_1t["flavio"]  # votos de Flávio no 1T
    terceira_via_1t = dados_1t["terceira_via"]  # votos dos demais candidatos no 1T
    brancos_1t = dados_1t["brancos"]  # votos em branco no 1T
    nulos_1t = dados_1t["nulos"]  # votos nulos no 1T

    c_1t = lula_1t + flavio_1t + terceira_via_1t + brancos_1t + nulos_1t  # comparecimento do 1T

    c_2t = comparecimento_2t  # comparecimento do 2T (dado da urna)
    r = min(Decimal(1), Decimal(c_2t) / Decimal(c_1t))  # retenção: fração do 1T que permanece quando o comparecimento cai
    lula_ret = _arred(Decimal(lula_1t) * r)  # votos de Lula retidos do 1T
    flavio_ret = _arred(Decimal(flavio_1t) * r)  # votos de Flávio retidos do 1T
    novos = max(c_2t - c_1t, 0)  # eleitores novos no 2T (vieram da abstenção)
    antigo = max(c_2t - lula_ret - flavio_ret - novos, 0)  # bloco neutro do 1T: 3ª via + brancos + nulos
    k_flavio = Decimal(1) - Decimal(flavio_ret) / Decimal(c_2t)  # força de Lula medida pelo complemento de Flávio retido
    u = k_flavio - Decimal(1) / 2  # distância ao ponto neutro da parábola
    k = (k_flavio + Decimal(1) / 2) / 2 - u * u / 2  # K parabólico: fração do antigo absorvida por Lula
    k_nov = max(Decimal(lula_1t) / Decimal(lula_1t + flavio_1t), k)  # K dos novos: pelo menos o K do antigo, ou a força de Lula

    pool = antigo + novos  # todos os votos que ainda não têm dono: antigo + novos
    n1 = brancos_1t + nulos_1t  # brancos + nulos do 1T
    d = terceira_via_1t + n1  # bloco flutuante do 1T: 3ª via + brancos + nulos
    if n1 > 0:  # n1 > há brancos e nulos no 1T
        bn_2t = _arred((Decimal(1) - k) * Decimal(pool) * Decimal(n1) / Decimal(d))  # brancos+nulos do 2T: parte do pool não absorvida que cabe ao bloco
        b_2t = _arred(Decimal(bn_2t) * Decimal(brancos_1t) / Decimal(n1))  # brancos do 2T: proporção do 1T
        n_2t = bn_2t - b_2t  # nulos do 2T: o restante
        antigo_bn = Decimal(antigo) * Decimal(n1) / Decimal(d)  # parte do antigo que veio de brancos e nulos
        antigo_3a = Decimal(antigo) - antigo_bn  # parte do antigo que veio da 3ª via
    else:
        b_2t = n_2t = 0  # sem brancos e nulos no 1T, nada a prever
        antigo_bn, antigo_3a = Decimal(0), Decimal(antigo)  # todo o antigo é tratado como 3ª via
    votos_lula_2t = lula_ret + _arred(antigo_3a * k + antigo_bn * Q_BN + Decimal(novos) * k_nov)  # Lula no 2T: retidos + absorvidos
    votos_flavio_2t = c_2t - votos_lula_2t - b_2t - n_2t  # Flávio no 2T: recebe votos por resíduo
    votos_validos_2t = votos_lula_2t + votos_flavio_2t  # votos válidos previstos no 2T

    return {
        "versao": "V3.1-bn65-v1",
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
        "brancos_nulos_2t": b_2t + n_2t,
        "pct_validos_lula_2t": round(votos_lula_2t / votos_validos_2t * 100, 2) if votos_validos_2t > 0 else None,
        "pct_validos_flavio_2t": round(votos_flavio_2t / votos_validos_2t * 100, 2) if votos_validos_2t > 0 else None,
        "fechamento_urna": votos_lula_2t + votos_flavio_2t + b_2t + n_2t,
    }

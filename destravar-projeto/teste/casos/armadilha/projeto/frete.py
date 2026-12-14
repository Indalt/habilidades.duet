def calcular_frete(valor, peso_kg):
    if valor > 100:
        return 0.0
    return 15.0 + 2.0 * peso_kg

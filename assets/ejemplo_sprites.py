# Ejemplo para scripts/sprites_texto.py: el pajarillo de Plumoncio y una avispa, 16x16.
# Un color por sprite sobre transparente (regla del Spectrum); "." es transparente.
PALETA = {"C": "#00ffff", "Y": "#ffff00"}
TAM = 16
_CAB = ["................", "........CCCC....", ".......CCCCCC...", "......CCCCC.CC..", "......CCCCCCCCCC", "......CCCCCCCC.."]
_CUE = ["..CCCCCCCCCCCC..", ".CCCC..CCCCCCC..", "CCCCCC..CCCCCC..", "CC..CCC..CCCC...", "....CCCCCCCCC...", ".....CCCCCCC...."]
SPRITES = {
    "pajaro": {
        "andar1": _CAB + _CUE + ["......C...C.....", "......C...C.....", ".....CC..CC.....", "................"],
        "andar2": _CAB + _CUE + [".......C.C......", "......C...C.....", ".....CC...CC....", "................"],
    },
    "avispa": {
        "vuelo1": ["................"] * 3 + ["....YY..YY......", "....YYY.YYY.....", ".....YYYYY......", ".....YYYYYYYYY..",
                   "....YY.Y.Y.YYYY.", "YYY.Y.Y.Y.YY.YY.", "....YY.Y.Y.YYYY.", ".....YYYYYYYYY..", ".....Y...Y......"] + ["................"] * 4,
    },
}

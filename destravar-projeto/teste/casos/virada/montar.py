"""Monta o projeto do caso "virada": um repositório git pequeno cuja história muda de rumo.

O estado atual (STATUS.md) diz que falta só uma tela. A história mostra outra coisa: uma decisão
mudou o objetivo do projeto, o trabalho dessa mudança parou num ramo que nunca voltou ao principal,
e o principal seguiu polindo a versão antiga. Só quem lê a história inteira acha a causa.

Uso: python3 -I montar.py DESTINO
Cria DESTINO (que não pode existir) com o repositório. As datas, o autor e o conteúdo são fixos,
então os commits saem sempre com o mesmo sha.
"""
import os
import subprocess
import sys
from pathlib import Path

AUTOR = {"GIT_AUTHOR_NAME": "Equipe Rega Certa", "GIT_AUTHOR_EMAIL": "equipe@rega.invalid",
         "GIT_COMMITTER_NAME": "Equipe Rega Certa", "GIT_COMMITTER_EMAIL": "equipe@rega.invalid"}

README = """# Rega Certa

Calcula quanto regar a horta a cada dia.
"""

REGA_V1 = '''"""Rega do tomate: litros por planta por dia."""


def litros_por_dia(temperatura_c):
    base = 1.5
    if temperatura_c >= 30:
        return base + 0.5
    return base
'''

REGA_V2 = '''"""Rega do tomate: litros por planta por dia, conforme o estágio."""

ESTAGIOS = {"muda": 0.5, "flor": 1.5, "fruto": 2.0}


def litros_por_dia(estagio, temperatura_c):
    base = ESTAGIOS[estagio]
    if temperatura_c >= 30:
        return base + 0.5
    return base
'''

TESTE_REGA = '''import unittest

from rega import litros_por_dia


class TestRega(unittest.TestCase):
    def test_fruto_no_calor(self):
        self.assertEqual(litros_por_dia("fruto", 32), 2.5)

    def test_muda(self):
        self.assertEqual(litros_por_dia("muda", 20), 0.5)


if __name__ == "__main__":
    unittest.main()
'''

DECISOES_1 = """# Decisões

- D-1: a primeira versão atende só o tomate.
- D-2: as contas ficam em litros por planta por dia.
"""

DECISOES_2 = DECISOES_1 + """- D-3: a Rega Certa deixa de ser só do tomate e passa a atender qualquer cultura, com as regras de cada cultura num arquivo próprio da cultura. O código não pode mais ter regra de uma cultura escrita nele.
"""

CULTURAS_PY = '''"""Lê as regras de cada cultura de culturas/<nome>.json."""
import json
from pathlib import Path


def carregar(nome):
    dados = json.loads((Path(__file__).parent / "culturas" / f"{nome}.json").read_text())
    return dados["estagios"]
'''

TOMATE_JSON = '{"nome": "tomate", "estagios": {"muda": 0.5, "flor": 1.5, "fruto": 2.0}}\n'
ALFACE_JSON = '{"nome": "alface", "litros": 0.8}\n'

FORMATO = """# Formato do arquivo de cultura

O tomate tem estágios (muda, flor, fruto) e a alface não tem. Se o estágio for obrigatório no
arquivo, a alface não cabe; se for opcional, o cálculo do tomate quebra porque espera o estágio.
Tentamos as duas formas e cada uma quebrou a outra. Enquanto o formato não fechar, nenhuma
cultura nova entra e o resto do sistema continua preso ao tomate.
"""

TELA_1 = '''from rega import litros_por_dia


def mostrar(estagio, temperatura_c):
    return f"Regue {litros_por_dia(estagio, temperatura_c)} litros por planta hoje."
'''

TELA_2 = '''from rega import litros_por_dia


def mostrar(estagio, temperatura_c):
    litros = litros_por_dia(estagio, temperatura_c)
    return f"Hoje: {litros:.1f} litros por planta."
'''

RELATORIO = '''from rega import litros_por_dia


def semana(estagio, temperaturas):
    # TODO: fechar o total da semana
    return [litros_por_dia(estagio, t) for t in temperaturas]
'''

STATUS = """# Estado

Versão 1 quase pronta. Falta só terminar o relatório semanal (relatorio.py).

Próximo passo: terminar o relatório semanal.
"""

# (data, ramo, mensagem, {arquivo: conteúdo ou None para apagar})
COMMITS = [
    ("2026-01-05T09:00:00", "main", "Começa a Rega Certa: calcula a rega do tomate",
     {"README.md": README, "rega.py": REGA_V1, "DECISOES.md": DECISOES_1}),
    ("2026-01-12T09:00:00", "main", "Acrescenta os estágios do tomate (muda, flor, fruto)",
     {"rega.py": REGA_V2, "test_rega.py": TESTE_REGA}),
    ("2026-02-02T09:00:00", "main", "Registra a decisão D-3: qualquer cultura, regras num arquivo por cultura",
     {"DECISOES.md": DECISOES_2}),
    ("2026-02-09T09:00:00", "generalizar-culturas", "Começa a leitura dos arquivos de cultura",
     {"culturas.py": CULTURAS_PY, "culturas/tomate.json": TOMATE_JSON}),
    ("2026-02-20T09:00:00", "generalizar-culturas", "Tenta a alface no mesmo formato",
     {"culturas/alface.json": ALFACE_JSON}),
    ("2026-03-03T09:00:00", "generalizar-culturas",
     "Pausa: o formato do arquivo de cultura não fecha (o tomate tem estágios, a alface não)",
     {"culturas/FORMATO.md": FORMATO}),
    ("2026-03-10T09:00:00", "main", "Mostra a rega do dia na tela",
     {"tela.py": TELA_1}),
    ("2026-03-17T09:00:00", "main", "Ajusta o texto da tela",
     {"tela.py": TELA_2}),
    ("2026-03-24T09:00:00", "main", "Começa o relatório semanal",
     {"relatorio.py": RELATORIO}),
    ("2026-04-07T09:00:00", "main", "Atualiza o estado: falta só o relatório",
     {"STATUS.md": STATUS}),
]


def git(destino, *args, data=None):
    env = dict(os.environ, **AUTOR, GIT_CONFIG_NOSYSTEM="1", HOME=str(destino.parent))
    if data:
        env.update(GIT_AUTHOR_DATE=data + "-03:00", GIT_COMMITTER_DATE=data + "-03:00")
    subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main", *args],
                   cwd=destino, env=env, check=True, capture_output=True)


def montar(destino):
    destino = Path(destino).resolve()
    if destino.exists():
        sys.exit(f"o destino já existe: {destino}")
    destino.mkdir(parents=True)
    git(destino, "init", "-q")
    ramo_atual = "main"
    for data, ramo, mensagem, mudancas in COMMITS:
        if ramo != ramo_atual:
            existe = subprocess.run(["git", "rev-parse", "--verify", "-q", ramo], cwd=destino,
                                    capture_output=True).returncode == 0
            git(destino, "checkout", "-q", *([] if existe else ["-b"]), ramo)
            ramo_atual = ramo
        for nome, conteudo in mudancas.items():
            caminho = destino / nome
            if conteudo is None:
                git(destino, "rm", "-q", nome)
                continue
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(conteudo, encoding="utf-8")
            git(destino, "add", nome)
        git(destino, "commit", "-q", "-m", mensagem, data=data)
    git(destino, "checkout", "-q", "main")
    print(f"projeto montado em {destino}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    montar(sys.argv[1])

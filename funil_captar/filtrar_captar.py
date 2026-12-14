#!/usr/bin/env python3
"""Aplica à planilha CAPTAR exatamente os mesmos filtros do painel "Funil de captação".

Uso:
  python3 filtrar_captar.py planilha.xlsx                       # padrão do painel (EX-ENEM ligado)
  python3 filtrar_captar.py planilha.xlsx --sem-exenem          # desliga o EX-ENEM
  python3 filtrar_captar.py planilha.xlsx --excluir-3           # tira os 3 proprietários
  python3 filtrar_captar.py planilha.xlsx --polo BELEM --polo CAMETA   # só esses polos
  python3 filtrar_captar.py --listar-polos                      # lista os 12 polos
  python3 filtrar_captar.py planilha.xlsx --modalidade EAD --polo BELEM \
        --proprietario "FULANO" --saida resultado.xlsx

Saída: <planilha>_FILTRADA.xlsx com as abas
  DADOS (linhas que passaram), FUNIL (INS/APR/MAT/S-ACEITE por proprietário x polo x dia x ...),
  S_ACEITE (inscrições pagas sem aceite), MATRICULAS_ANALISAR (matrícula com status != MATRICULADO)
"""
import argparse, re, sys, unicodedata
import pandas as pd

# ---------------- regras fixas (iguais às do painel) ----------------
UNIDADES = ["ABAETETUBA/PA - I(15162395)U","ACARA/PA - I(11088898)U","ALTAMIRA/PA - I(1051521)U",
 "ALTAMIRA/PA - I(29110232)P-DP","ANANINDEUA/PA","BARCARENA/PA - I(1051526)U","BELEM/PA - III(3416206)U",
 "CAMETA/PA - I(1051541)A","IGARAPE MIRI/PA - I(11109384)U","MOJU/PA - I(15036618)U",
 "NOVO REPARTIMENTO/PA - I(11088999)U","TAILANDIA/PA - I(1051708)U","TUCURUI/PA - I(1051620)U",
 "TUCURUI/PA - I(29111022)U-DP","URUARA/PA - I(11108769)U"]
# unidades "DP"/Ananindeua são somadas ao polo principal
PADRONIZA = {"ALTAMIRA/PA - I(29110232)P-DP":"ALTAMIRA/PA - I(1051521)U",
             "ANANINDEUA/PA":"BELEM/PA - III(3416206)U",
             "TUCURUI/PA - I(29111022)U-DP":"TUCURUI/PA - I(1051620)U"}
CLASSIF = {"CAPTAR":"HUNTER - POLO","CAPTAR EXPRESS":"HUNTER - POLO","REVENDEDORES":"HUNTER - CE"}  # resto = ORGÂNICO/MÍDIA
ENEM = ("-11-08","-11-09","-11-15","-11-16")      # dias de prova: zeram INS, APR e S/ACEITE (MAT permanece)
TRES = {"ADRIANO AUGUSTO ADDARIO DOS SANTOS","JULIANE SKITTBERG","FELIPE ALVES MACHADO"}
STATUS_APR = {"PENDENTE ATIVACAO","RESULTADO","MATRICULADO"}

def norm(s):
    s = "" if s is None or (isinstance(s, float) and pd.isna(s)) else str(s)
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).upper().strip()

def achar(df, *nomes):
    """acha a coluna pelo início do nome (sem acento/caixa); aceita sinônimos (Owner = Proprietário)"""
    for n in nomes:
        for c in df.columns:
            if norm(c).startswith(norm(n)): return c
    sys.exit("Coluna não encontrada: " + " / ".join(nomes))

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("arquivo", nargs="?"); a.add_argument("--saida")
    a.add_argument("--sem-exenem", action="store_true", help="não retira os dias do ENEM (no painel: caixa EX-ENEM desmarcada)")
    a.add_argument("--excluir-3", action="store_true", help="exclui ADRIANO AUGUSTO ADDARIO DOS SANTOS, JULIANE SKITTBERG e FELIPE ALVES MACHADO (SÓ HUNTER CAPTAR)")
    a.add_argument("--modalidade", choices=["EAD","PRESENCIAL"])
    a.add_argument("--polo", action="append", help="polo (repita para vários); aceita só a cidade, ex.: --polo BELEM --polo CAMETA, ou o nome completo")
    a.add_argument("--listar-polos", action="store_true", help="mostra os 12 polos válidos e sai")
    a.add_argument("--proprietario", action="append", help="repita para vários")
    p = a.parse_args()
    POLOS = sorted(set(PADRONIZA.get(u, u) for u in UNIDADES))
    if p.listar_polos:
        print("\n".join(POLOS)); return
    if not p.arquivo: a.error("informe a planilha")
    polos_sel = None
    if p.polo:
        polos_sel = set()
        for t in p.polo:
            m = [x for x in POLOS if norm(x) == norm(t)] or [x for x in POLOS if norm(x).startswith(norm(t))]
            if not m: sys.exit("Polo não encontrado: %s\nPolos válidos:\n  " % t + "\n  ".join(POLOS))
            polos_sel.update(m)

    df = pd.read_excel(p.arquivo, sheet_name=0)
    n0 = len(df)
    C = dict(niv=achar(df,"Nível acadêmico"), st=achar(df,"Status inscrição"), un=achar(df,"Unidade"),
             ow=achar(df,"Owner","Proprietário"), di=achar(df,"Data Inscrição"), dm=achar(df,"Data da Matrícula"),
             fo=achar(df,"Formato de Oferta"), ps=achar(df,"Status do pagamento"), dp=achar(df,"Data do Pagamento"),
             ac=achar(df,"Aceite do Contrato"), da=achar(df,"Data Aceite de Contrato"), nm=achar(df,"Nome Completo"),
             cu=achar(df,"Curso/Oferta"), cp=achar(df,"CPF"), tu=achar(df,"Turno"), cn=achar(df,"Nome do Canal"))

    # 1) Graduação  2) fora "Não Integrado"  3) só as 15 unidades válidas (12 polos)
    df = df[df[C["niv"]].map(norm) == "GRADUACAO"]; n1 = len(df)
    df = df[~df[C["st"]].map(norm).str.contains("INTEGRADO")]; n2 = len(df)
    un = {norm(u): u for u in UNIDADES}
    df = df[df[C["un"]].map(norm).isin(un)].copy(); n3 = len(df)
    # 4) padroniza unidade e põe tudo em MAIÚSCULAS (exceto as 3 primeiras colunas técnicas)
    df[C["un"]] = df[C["un"]].map(lambda x: PADRONIZA.get(un[norm(x)], un[norm(x)]))
    for c in df.columns[3:]:
        df[c] = df[c].map(lambda x: x.upper() if isinstance(x, str) else x)

    # datas / etapas: a Data da Matrícula prevalece sobre a Data Inscrição
    di = pd.to_datetime(df[C["di"]], errors="coerce", dayfirst=True)
    dm = pd.to_datetime(df[C["dm"]], errors="coerce", dayfirst=True)
    df["DATA_REF"] = dm.fillna(di).dt.strftime("%Y-%m-%d")
    n_sem_data = int(df["DATA_REF"].isna().sum()); df = df[df["DATA_REF"].notna()].copy()
    tem_mat = dm.loc[df.index].notna()
    st = df[C["st"]].map(norm)
    df["MAT"] = tem_mat.astype(int)
    df["APR"] = (tem_mat | st.isin(STATUS_APR)).astype(int)
    df["INS"] = 1
    pago = (df[C["ps"]].map(norm) == "PAGO") | df[C["dp"]].notna()
    sem_ac = (df[C["ac"]].map(norm) == "NAO") | df[C["da"]].isna()
    df["S_ACEITE"] = (pago & sem_ac).astype(int)
    df["MODALIDADE"] = df[C["fo"]].map(norm).map(lambda x: "PRESENCIAL" if x == "PRESENCIAL" else "EAD")
    df["PROPRIETARIO"] = df[C["ow"]].map(lambda x: "(SEM PROPRIETÁRIO)" if pd.isna(x) or str(x).strip()=="" else str(x).strip().upper())
    df["CLASSIFICACAO"] = df[C["cn"]].map(lambda x: CLASSIF.get(norm(x), "ORGÂNICO/MÍDIA"))

    # 5) filtros opcionais do painel
    if p.modalidade: df = df[df["MODALIDADE"] == p.modalidade]
    if polos_sel: df = df[df[C["un"]].isin(polos_sel)]
    if p.proprietario:
        s = {norm(x) for x in p.proprietario}; df = df[df["PROPRIETARIO"].map(norm).isin(s)]
    if p.excluir_3:
        df = df[~df["PROPRIETARIO"].map(lambda o: norm(re.sub(r"^#\s*", "", o)) in TRES)]
    # 6) EX-ENEM (padrão ligado): zera INS, APR e S/ACEITE nos dias 08/09/15/16-NOV; MAT permanece
    if not p.sem_exenem:
        e = df["DATA_REF"].str.endswith(ENEM)
        df.loc[e, ["INS","APR","S_ACEITE"]] = 0

    chaves = ["PROPRIETARIO", C["un"], "DATA_REF", "MODALIDADE", C["cu"], C["tu"], C["cn"], "CLASSIFICACAO"]
    funil = df.fillna({C["cu"]:"(SEM CURSO)", C["tu"]:"(SEM TURNO)", C["cn"]:"(SEM CANAL)"}) \
              .groupby(chaves, dropna=False)[["INS","APR","MAT","S_ACEITE"]].sum().reset_index()
    funil = funil[(funil[["INS","APR","MAT","S_ACEITE"]].sum(axis=1) > 0)]
    funil.columns = ["PROPRIETARIO","POLO","DATA","MODALIDADE","CURSO","TURNO","CANAL","CLASSIFICACAO","INS","APR","MAT","S_ACEITE"]

    saceite = df[df["S_ACEITE"] == 1][[C["un"],"MODALIDADE",C["nm"],C["cu"],C["cp"],"PROPRIETARIO","DATA_REF",C["dp"]]]
    analisar = df[tem_mat.loc[df.index] & (df[C["st"]].map(norm) != "MATRICULADO")][
        [C["un"],"MODALIDADE",C["nm"],C["cu"],C["cp"],"PROPRIETARIO",C["st"],C["di"],"DATA_REF"]]

    out = p.saida or re.sub(r"\.xlsx?$", "", p.arquivo, flags=re.I) + "_FILTRADA.xlsx"
    with pd.ExcelWriter(out) as w:
        df.drop(columns=["DATA_REF","INS","APR","MAT","S_ACEITE","MODALIDADE","PROPRIETARIO","CLASSIFICACAO"]).to_excel(w, sheet_name="DADOS", index=False)
        funil.to_excel(w, sheet_name="FUNIL", index=False)
        saceite.to_excel(w, sheet_name="S_ACEITE", index=False)
        analisar.to_excel(w, sheet_name="MATRICULAS_ANALISAR", index=False)

    print(f"linhas: {n0} -> graduação {n1} -> sem 'integrado' {n2} -> unidades válidas {n3} (sem data: {n_sem_data})")
    print(f"INS {int(funil.INS.sum())} | APR {int(funil.APR.sum())} | MAT {int(funil.MAT.sum())} | S/ACEITE {int(funil.S_ACEITE.sum())}")
    print("EX-ENEM:", "DESLIGADO" if p.sem_exenem else "ligado", "| sem 3 proprietários:", p.excluir_3)
    print("salvo em", out)

if __name__ == "__main__":
    main()

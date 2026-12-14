import pandas as pd, unicodedata, sys
src='/root/.claude/uploads/3462a5d9-0fb6-5060-8771-210916fc836c/7191ce76-CAPTAR_27.2_-_FILTRO_GERAL_01-12-2026_09-08-54.xlsx'
um='/root/.claude/uploads/3462a5d9-0fb6-5060-8771-210916fc836c/20639bfa-NOME_UNIDADES_VALIDAS_CAPTAR.xlsx'
df=pd.read_excel(src,sheet_name=0)
u=pd.read_excel(um)
mp=dict(zip(u.iloc[:,0].str.strip(),u.iloc[:,1]))
# resolve '=A2' style
for k,v in list(mp.items()):
    if isinstance(v,str) and v.startswith('='): mp[k]=k
mp['MOJU/PA - I(15036618)U']='MOJU/PA - I(15036618)U'
NIV,ST,UN='Nível acadêmico (Candidato) (Candidato)','Status inscrição','Unidade (Candidato) (Candidato)'
n0=len(df)
df=df[df[NIV].astype(str).str.strip().str.upper()=='GRADUACAO']; n1=len(df)
df=df[~df[ST].astype(str).str.lower().str.contains('integrado')]; n2=len(df)
df=df[df[UN].astype(str).str.strip().isin(mp)]; n3=len(df)
df=df.copy(); df[UN]=df[UN].astype(str).str.strip().map(mp)
tech=list(df.columns[:3])
for c in df.columns:
    if c in tech: continue
    if pd.api.types.is_string_dtype(df[c]) or df[c].dtype==object: df[c]=df[c].map(lambda x:x.upper() if isinstance(x,str) else x)
print(n0,n1,n2,n3)
print(df[UN].value_counts()); print(df[ST].value_counts())
df['_ins']=pd.to_datetime(df['Data Inscrição']); df['_mat']=df['Data da Matrícula'].notna()
print(df['_mat'].sum(), pd.crosstab(df[ST],df['_mat']))
print(df['Owner'].nunique(), df['Owner'].isna().sum())
df.to_pickle('clean.pkl')

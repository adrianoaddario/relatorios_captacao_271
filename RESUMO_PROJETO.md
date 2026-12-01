# Dashboard Captação 271 — Resumo do projeto

**Artefato publicado:** https://claude.ai/artifact/8ZpnuZZ4bdCv5SWzynuEHN (tipo Data/Dashboard)
**Escopo:** Graduação, Pará · grupos GE8/GE4 · 12 polos · EAD/Presencial · formatos de oferta
**Fontes:** planilhas Prisma `meta_mes_271`, `meta_CICLO_271`, `meta_CURSOS_271`

## Estado atual (publicado)
- `files/dash.js` v37 · `files/index.html` v35 · `files/dash.css` v32 · `files/fonts.css` v1
- Datasets: `polos`, `formatos`, `cursos`, `ampli` (`source:{kind:'file',url:'/_blob/ID',format:'json'}`)
- Última entrega: exportação de imagem dos cards nítida (SVG já no tamanho final: 3x individual, 2x no .zip).

## Abas (ordem)
Mês · Ciclo · Polos · Cursos · Farol · Foco na meta · Cards completos · Atualizar dados (só editores)
- Mês/Ciclo: geral, funil, zerados, gap. Cursos: ranking, com matrícula, zerados, cards por polo.
- Farol: ranking % meta, 1 linha por polo×modalidade, bloco Ciclo com META/MAT/% META/% YoY.
- Cards: texto copiável por formato, oportunidades, exportar PNG (retrato fiel), baixar todos (.zip) com animação.
- Upload de planilhas atualizadas direto no dashboard (leitor xlsx próprio, publica via assets + db).
- Filtros globais: grupo (GE8/GE4), modalidade, formato (em Cursos). Alerta de polo zerado no mês.

## Conceitos técnicos
- `dash.calc` / `dash.draw`; script só escreve em elementos `data-draw`; elementos `hidden` não executam drawings.
- Variantes de calc por sufixo `_ead,_pres,_ge8,_ge4`. Períodos internos: `mes`, `acum` (=Ciclo).
- Arredondamento aditivo: meta por linha `Math.round`; formatos por maior resto para somar à meta do polo×modalidade.
- Capability `downloads` (`save({filename,data})`). Fontes embutidas: Bricolage Grotesque, Hanken Grotesk.
- localStorage `cp-*` guarda modo, grupo, período, ordens.

## Fonte local do build
Scratchpad: `/tmp/claude-0/-home-user-relatorios-captacao-271/aae28f00-7256-56f1-91fa-348700cb781a/scratchpad/`
- Gerador atual `gen30.py` (cadeia patch27→30) → `fin.py` → `doc3_index.html`; CSS em `newcss.css`
- Módulos JS: `snap_code.js`, `zip_code.js`, `upload_code.js`, `farol_code.js`, `meta_code.js`, `ucards_code.js`
- Testes: `syn.js` (sintaxe), `harness6.js` (Chromium com dados live)
- Dados: `polos3.json`, `formatos2.json`, `cursos.json`, `ampli.json`
- Transcrição completa: `/root/.claude/projects/-home-user-relatorios-captacao-271/aae28f00-7256-56f1-91fa-348700cb781a.jsonl`
- (Scratchpad é efêmero: se quiser preservar o build, copie para o repositório.)

## Dados e consistência
- Mês: meta 140 consistente em todos os níveis. Ciclo: meta 3.276 (soma de linhas).
- AMPLI Cametá fora dos totais. Diferenças Mês×Ciclo e CURSOS (−1) já informadas.

## Em aberto
1. Confirmar se as imagens exportadas agora saem nítidas no navegador do usuário (se não, informar qual navegador).
2. Usuário relatou "meta do mês não bate nos cards": não reproduzido; falta exemplo/captura de qual número está errado.

## Preferências do usuário
Modo JARVIS: direto, crítico, sem elogios vazios, levemente sarcástico quando útil. Prefere tabelas a barras, fontes maiores, menos ruído.

/* ==========================================================================
   01 — EXECUTIVE ANALYSIS JOURNEY (8 Structured Accessible Sections)
   Authoritative source: README.md + shared audited Harness Snapshot.
   ========================================================================== */
(function (global) {
  'use strict';

  const EXECUTIVE_SECTIONS = [
    { id: 'exec-01', num: '01', en: '01. The Project', pt: '01. O Projeto', shortEn: 'The Project', shortPt: 'O Projeto' },
    { id: 'exec-02', num: '02', en: '02. Why It Matters', pt: '02. Por Que Importa', shortEn: 'Why It Matters', shortPt: 'Por Que Importa' },
    { id: 'exec-03', num: '03', en: '03. Where the Data Comes From', pt: '03. De Onde Vêm os Dados', shortEn: 'Data Sources', shortPt: 'Fonte dos Dados' },
    { id: 'exec-04', num: '04', en: '04. How It Works', pt: '04. Como Funciona', shortEn: 'How It Works', shortPt: 'Como Funciona' },
    { id: 'exec-05', num: '05', en: '05. Extraction Harness — Guided Experience', pt: '05. Extraction Harness — Experiência Guiada', shortEn: 'Guided Harness', shortPt: 'Harness Guiado' },
    { id: 'exec-06', num: '06', en: '06. What We Found — Analytical Results', pt: '06. O Que Encontramos — Resultados Analíticos', shortEn: 'Results', shortPt: 'Resultados' },
    { id: 'exec-07', num: '07', en: '07. Limitations and Transparency', pt: '07. Limitações e Transparência', shortEn: 'Limitations', shortPt: 'Limitações' },
    { id: 'exec-08', num: '08', en: "08. What's Next", pt: '08. Próximos Passos', shortEn: "What's Next", shortPt: 'Próximos Passos' }
  ];

  let activePipelineStep = 0;
  let guidedHarnessStep = 6;
  let execMonthlyMetric = 'chapter_v_aihs';

  function getAgeLabelPt(ageEn) {
    const map = {
      '< 1 year': 'Menores de 1 ano',
      '1 to 4 years': '1 a 4 anos',
      '5 to 9 years': '5 a 9 anos',
      '10 to 14 years': '10 a 14 anos',
      '15 to 17 years': '15 a 17 anos'
    };
    return map[ageEn] || ageEn;
  }

  function chartMetaBarHtml(esc, isEn, cfg) {
    return `
      <div class="chart-meta-bar">
        <span><strong>${isEn ? 'Population:' : 'População:'}</strong> ${esc(cfg.population)}</span>
        <span><strong>${isEn ? 'Period:' : 'Período:'}</strong> ${esc(cfg.period)}</span>
        <span><strong>${isEn ? 'Unit:' : 'Unidade:'}</strong> ${esc(cfg.unit)}</span>
        <span><strong>${isEn ? 'Denominator:' : 'Denominador:'}</strong> ${esc(cfg.denominator)}</span>
      </div>
    `;
  }

  function renderSection01(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    return `
      <article class="codex-card accent">
        <p class="codex-eyebrow">${isEn ? '01 · Overview in Plain Language' : '01 · Apresentação Acessível'}</p>
        <h2 style="font-size:20px; margin-bottom:10px;">${isEn ? 'What is Health Data Science & Engineering — SIH/SUS?' : 'O que é o projeto Engenharia & Ciência de Dados em Saúde — SIH/SUS?'}</h2>
        <p style="margin:0 0 12px; line-height:1.65;">
          ${isEn
            ? 'This initiative emerged from a practical need: making public healthcare records in Brazil more accessible, organized, verifiable, and useful for generating reliable knowledge. Although government hospitalization files are publicly released, turning raw compressed administrative records into trustworthy datasets remains a major barrier for students, researchers, healthcare workers, and public health managers.'
            : 'Esta iniciativa nasceu de uma necessidade prática: tornar dados públicos de saúde mais acessíveis, organizados, confiáveis e úteis para a geração de conhecimento. Embora os arquivos hospitalares do SUS sejam públicos, transformar microdados administrativos brutos em informações compreensíveis e auditáveis ainda é um grande desafio para estudantes, pesquisadores, profissionais de saúde e gestores.'}
        </p>
        <p style="margin:0 0 16px; line-height:1.65; color:var(--muted);">
          ${isEn
            ? 'Instead of producing one-off spreadsheets or isolated scripts, the project establishes an integrated Data Engineering and Data Science infrastructure—combining controlled data acquisition, automated quality rules, mathematical reconciliation, relational SQL modeling, and bilingual documentation.'
            : 'Em vez de gerar planilhas avulsas ou gráficos isolados, o projeto constrói uma infraestrutura integrada de Engenharia e Ciência de Dados em Saúde — unindo coleta controlada, padronização em Python, regras de qualidade, reconciliação matemática, modelagem SQL e documentação transparente.'}
        </p>

        <div class="grid-3">
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'What It Is' : 'O Que É'}</p>
            <p class="profile-item-val">${isEn ? 'Analytical & methodological data infrastructure for public SUS hospital admission records.' : 'Infraestrutura analítica e metodológica para microdados públicos de internação hospitalar do SUS.'}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'What It Is NOT' : 'O Que NÃO É'}</p>
            <p class="profile-item-val">${isEn ? 'Not a clinical diagnosis tool, medical record system, or patient-tracking portal.' : 'Não é sistema de decisão clínica, prontuário eletrônico ou ferramenta de rastreio individual de pacientes.'}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Current Verified Basis' : 'Base Verificada Atual'}</p>
            <p class="profile-item-val">${isEn ? `${m.annualYear} 12-month cohort (${m.annualAccepted.toLocaleString()} AIHs) + ${cfg.automatedTestCount || 44} automated tests.` : `Coorte anual ${m.annualYear} (${m.annualAccepted.toLocaleString()} AIHs) + ${cfg.automatedTestCount || 44} testes automatizados.`}</p>
          </div>
        </div>
      </article>
    `;
  }

  function renderSection02(ctx, m) {
    const { isEn } = ctx;
    return `
      <article class="codex-card accent">
        <p class="codex-eyebrow">${isEn ? '02 · Problem Statement & Public Value' : '02 · Problema Resolvido & Relevância'}</p>
        <h2 style="font-size:20px; margin-bottom:10px;">${isEn ? 'Why Transforming Raw Public Health Data Matters' : 'Por Que Transformar Registros Públicos Brutos Importa'}</h2>
        <div class="callout" style="margin-bottom:14px;">
          <p class="callout-title">${isEn ? 'The Operational & Analytical Gap' : 'A Lacuna Operacional e Analítica'}</p>
          <p class="muted" style="color:var(--text);">
            ${isEn
              ? 'Public DATASUS files use compressed .dbc formats, multi-unit age codes (days, months, years, 100+), and billing structures (AIHs) where naive filtering can easily distort results, miscount patients, or lose track of excluded records.'
              : 'Os arquivos públicos do DATASUS usam compressão .dbc, codificações especiais de idade (dias, meses, anos, centenários) e unidades administrativas de faturamento (AIHs) nas quais uma filtragem improvisada distorce números, confunde pacientes únicos ou perde o rastro dos registros descartados.'}
          </p>
        </div>

        <div class="grid-2">
          <div class="sub-tile">
            <h3 style="margin-bottom:6px;">${isEn ? 'For Public Health Managers & Professionals' : 'Para Gestores e Profissionais de Saúde'}</h3>
            <p class="muted">${isEn ? 'Provides territorially delimited hospital admission indicators (Montes Claros/MG, ages 0–17) with clear disclaimers on what hospital billing data can and cannot represent.' : 'Entrega indicadores territorialmente delimitados (Montes Claros/MG, 0–17 anos) com clareza sobre o que os dados de internação hospitalar representam — evitando conclusões clínicas ou populacionais indevidas.'}</p>
          </div>
          <div class="sub-tile">
            <h3 style="margin-bottom:6px;">${isEn ? 'For Researchers & Students' : 'Para Pesquisadores e Estudantes'}</h3>
            <p class="muted">${isEn ? 'Documents exact SIH/SUS field dictionaries, date checks, ICD-10 grouping, and explicit step-by-step exclusions so every metric can be audited back to the raw file.' : 'Disponibiliza dicionário verificado contra microdados reais, regras de exclusão passo a passo e separação rigorosa entre códigos X60–X84, diagnósticos primários e secundários.'}</p>
          </div>
          <div class="sub-tile">
            <h3 style="margin-bottom:6px;">${isEn ? 'For Data & Software Evaluators' : 'Para Avaliadores Técnicos e Recrutadores'}</h3>
            <p class="muted">${isEn ? `Demonstrates production-minded safeguards: SHA-256 checksums, crash-resilient manifests, ${m.annualRaw.toLocaleString()} raw rows reconciled down to zero unaccounted records, and safety locks on bulk downloads.` : `Demonstra boas práticas reais de engenharia: integridade SHA-256, manifestos de execução, reconciliação exata de ${m.annualRaw.toLocaleString()} registros brutos e travas contra extrações irrestritas.`}</p>
          </div>
          <div class="sub-tile">
            <h3 style="margin-bottom:6px;">${isEn ? 'Connecting Technology & Society' : 'Aproximando Tecnologia e Sociedade'}</h3>
            <p class="muted">${isEn ? 'Bridges frontline SUS healthcare experience with modern Python, SQL, and automated testing to turn public records into responsible civic knowledge.' : 'Conecta a vivência prática na rede pública de saúde com Python, SQL e testes automatizados para transformar dados abertos em conhecimento responsável.'}</p>
          </div>
        </div>
      </article>
    `;
  }

  function renderSection03(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    return `
      <article class="codex-card accent">
        <p class="codex-eyebrow">${isEn ? '03 · Data Provenance & Research Delimitation' : '03 · Origem dos Dados & Recorte da Pesquisa'}</p>
        <h2 style="font-size:20px; margin-bottom:10px;">${isEn ? 'Where the Data Comes From (and Exact Boundaries)' : 'De Onde Vêm os Dados e Qual é o Recorte Exato'}</h2>
        <div class="grid-3" style="margin-bottom:14px;">
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Primary Source' : 'Fonte Primária'}</p>
            <p class="profile-item-val">DATASUS / SIH-SUS</p>
            <p class="muted" style="margin-top:4px;">${isEn ? 'Official public Hospital Information System of Brazil’s Unified Health System.' : 'Sistema de Informações Hospitalares do SUS disponibilizado oficialmente pelo DATASUS.'}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'File Type & Unit' : 'Tipo de Arquivo & Unidade'}</p>
            <p class="profile-item-val">${isEn ? 'Reduced AIH Microdata (RD*.dbc)' : 'Microdados de AIH Reduzida (RD*.dbc)'}</p>
            <p class="muted" style="margin-top:4px;">${isEn ? 'Anonymized inpatient billing authorizations (AIHs) across public and SUS-contracted hospitals.' : 'Autorizações de Internação Hospitalar anonimizadas de hospitais públicos e conveniados ao SUS.'}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Care Setting' : 'Ambiente Assistencial'}</p>
            <p class="profile-item-val">${isEn ? 'Hospital Admissions Only' : 'Exclusivamente Internações Hospitalares'}</p>
            <p class="muted" style="margin-top:4px;">${isEn ? 'Does NOT include outpatient clinics, CAPS, emergency visits without admission, or private care.' : 'NÃO inclui atendimentos ambulatoriais, CAPS, pronto-socorro sem internação ou rede privada não SUS.'}</p>
          </div>
        </div>

        <div class="grid-3" style="margin-bottom:14px;">
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Geographic Scope' : 'Recorte Territorial'}</p>
            <p class="profile-item-val">Montes Claros (MG) · <span class="mono">MUNIC_RES = 314330</span></p>
            <p class="muted" style="margin-top:4px;">${isEn ? 'Residents of Montes Claros (even if hospitalized elsewhere); hospital location (MUNIC_MOV) kept supplementary.' : 'Residentes em Montes Claros (mesmo se internados em outra cidade); local do hospital (MUNIC_MOV) é complementar.'}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Population Scope' : 'População-Alvo'}</p>
            <p class="profile-item-val">${isEn ? 'Residents Aged 0–17 Years' : 'Residentes de 0 a 17 Anos'}</p>
            <p class="muted" style="margin-top:4px;">${isEn ? '5 pediatric strata: <1 yr, 1–4, 5–9, 10–14, and 15–17 years decoded via COD_IDADE + IDADE.' : '5 faixas etárias (<1 ano, 1–4, 5–9, 10–14 e 15–17 anos) decodificadas por COD_IDADE + IDADE.'}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Intended Historical Period' : 'Período Pretendido'}</p>
            <p class="profile-item-val">2015–2025 · <span class="mono">${esc(m.covValidated)}/${esc(m.covTotal)}</span></p>
            <p class="muted" style="margin-top:4px;">${isEn ? `Subject to validation: all 12 months of ${m.annualYear} are validated; ${m.covPending} months (2015–2023 & 2025) remain pending.` : `Sujeito à validação: os 12 meses de ${m.annualYear} estão validados; ${m.covPending} meses (2015–2023 e 2025) seguem pendentes.`}</p>
          </div>
        </div>

        <div class="callout">
          <p class="callout-title">${isEn ? 'Key Scientific Distinction: Hospitalizations vs. Community Prevalence' : 'Distinção Científica Essencial: Internações vs. Prevalência na População'}</p>
          <p class="muted" style="color:var(--text);">
            ${isEn
              ? 'This project analyzes recorded SUS inpatient hospital admissions (AIHs), NOT the total prevalence of mental and behavioral disorders in children and adolescents in the city.'
              : 'Este projeto analisa registros administrativos de internações hospitalares pelo SUS (AIHs) — e NÃO a prevalência total de transtornos mentais na população infantojuvenil do município.'}
          </p>
        </div>
      </article>
    `;
  }

  function renderSection04(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const nodes = [
      {
        code: '01',
        title: 'DATASUS',
        subEn: 'Official FTP (.dbc)',
        subPt: 'FTP Oficial (.dbc)',
        inEn: 'Monthly compressed SIH/SUS state files (e.g. RDMG2401.dbc .. RDMG2412.dbc).',
        inPt: 'Arquivos mensais comprimidos do SIH/SUS por UF (ex.: RDMG2401.dbc .. RDMG2412.dbc).',
        whatEn: 'Remote availability and exact file byte-size are verified before any download starts.',
        whatPt: 'Verifica-se disponibilidade remota e tamanho exato em bytes antes de iniciar qualquer download.',
        outEn: 'Immutable raw .dbc archived under data/raw/sihsus/ with .meta.json provenance.',
        outPt: 'Arquivo .dbc bruto preservado sem alterações em data/raw/sihsus/ com metadados .meta.json.'
      },
      {
        code: '02',
        title: 'EXTRACTION HARNESS',
        subEn: 'Controlled Acquisition',
        subPt: 'Aquisição Controlada',
        inEn: 'Single-month pilot or authorized 12-month reference year selection.',
        inPt: 'Seleção controlada de uma competência ou de um ano de referência autorizado (12 meses).',
        whatEn: 'Computes SHA-256 hashes, blocks duplicate imports, records JSONL execution manifests, and keeps Mode 3 (2015–2025) locked.',
        whatPt: 'Calcula hash SHA-256, bloqueia duplicidades, registra manifestos JSONL e mantém o Modo 3 (2015–2025) travado.',
        outEn: 'Audited execution event (PASSED / FAILED) and traceable artifact manifest.',
        outPt: 'Evento auditável de execução (PASSED / FAILED) e manifesto rastreável de artefatos.'
      },
      {
        code: '03',
        title: 'PYTHON / ETL',
        subEn: 'Decompression & Transform',
        subPt: 'Descompressão & ETL',
        inEn: 'Preserved raw .dbc binary tables (113 source columns per Minas Gerais month).',
        inPt: 'Tabelas binárias brutas preservadas (113 colunas originais por competência de MG).',
        whatEn: 'Decompresses via pyreaddbc, applies Stage 1 residence filter (MUNIC_RES=314330), and normalizes multi-unit COD_IDADE + IDADE into 0–17 strata.',
        whatPt: 'Descomprime via pyreaddbc, aplica filtro territorial (MUNIC_RES=314330) e normaliza COD_IDADE + IDADE para faixas de 0–17 anos.',
        outEn: `Clean Parquet/CSV cohorts (${m.annualAccepted.toLocaleString()} accepted 2024 AIHs) plus traceable *_rejected.csv logs.`,
        outPt: `Coortes limpas em Parquet/CSV (${m.annualAccepted.toLocaleString()} AIHs aceitas em 2024) + CSVs rastreáveis de rejeitados.`
      },
      {
        code: '04',
        title: 'DATA VALIDATION',
        subEn: 'Quality & Reconciliation',
        subPt: 'Qualidade & Reconciliação',
        inEn: 'Accepted rows, stage exclusion counts, dates, IDENT, DIAG_PRINC, and DIAS_PERM.',
        inPt: 'Registros aceitos, contagens por etapa, datas, IDENT, DIAG_PRINC e DIAS_PERM.',
        whatEn: 'Separates blocking errors (e.g. DT_SAIDA < DT_INTER) from warnings, checks mathematical balance, and enforces mutually exclusive ICD-10 rules.',
        whatPt: 'Separa erros bloqueantes (ex.: DT_SAIDA < DT_INTER) de alertas, confere reconciliação matemática e aplica CID-10 sem dupla contagem.',
        outEn: 'Zero unaccounted records across Stages 1–4 + epidemiological & annual closure metrics.',
        outPt: 'Zero registros sem rastreio nas Etapas 1–4 + métricas epidemiológicas e de fechamento anual.'
      },
      {
        code: '05',
        title: 'SQL',
        subEn: 'Relational Schema',
        subPt: 'Modelagem Relacional',
        inEn: 'Validated tabular datasets + methodological AIH-unit constraints.',
        inPt: 'Bases validadas + regras metodológicas para unidade de observação AIH.',
        whatEn: 'Defines normalized relational tables and analytical queries in sql/schema.sql and sql/epidemiological_queries.sql.',
        whatPt: 'Define tabelas normalizadas e consultas analíticas em sql/schema.sql e sql/epidemiological_queries.sql.',
        outEn: 'Implemented SQL layer (currently awaiting live DB load in Phase 3 analytics).',
        outPt: 'Camada SQL implementada (aguardando carga em banco ativo na fase analítica seguinte).'
      },
      {
        code: '06',
        title: 'VISUALIZATION',
        subEn: 'Static UI & Future BI',
        subPt: 'Painel & BI Futuro',
        inEn: 'Synchronized snapshot exported by Python CLI (dashboard_sync.py).',
        inPt: 'Snapshot sincronizado gerado localmente pela CLI Python (dashboard_sync.py).',
        whatEn: 'Powers both this bilingual Executive view and the Technical Workbench (and future Power BI .pbix after multi-year validation).',
        whatPt: 'Alimenta tanto esta Visão Executiva quanto o Painel Técnico (e futuro Power BI .pbix após série histórica).',
        outEn: 'Transparent static presentation clearly distinguishing DEMO vs. REAL local logs.',
        outPt: 'Apresentação estática transparente diferenciando claramente DEMO de logs REAIS locais.'
      }
    ];

    const current = nodes[activePipelineStep] || nodes[0];

    return `
      <article class="codex-card accent">
        <p class="codex-eyebrow">${isEn ? '04 · Interactive End-to-End Architecture' : '04 · Arquitetura Interativa Ponta a Ponta'}</p>
        <h2 style="font-size:20px; margin-bottom:6px;">${isEn ? 'How Data Travels Through the Pipeline' : 'Como os Dados Percorrem o Pipeline'}</h2>
        <p class="muted">${isEn ? 'Click any stage below to inspect what enters, what happens inside it, and what auditable artifact is produced.' : 'Clique em qualquer etapa abaixo para ver o que entra, o que acontece dentro dela e qual entrega auditável ela gera.'}</p>

        <div class="pipeline-flow" role="tablist" aria-label="${isEn ? 'Pipeline stages' : 'Etapas do pipeline'}">
          ${nodes.map((n, idx) => `
            <button type="button" class="pipeline-node ${idx === activePipelineStep ? 'active' : ''}" data-pipe-idx="${idx}">
              <span class="pipeline-step-num">${esc(n.code)}</span>
              <strong style="font-size:12px;">${esc(n.title)}</strong>
              <span class="muted" style="font-size:11px;">${esc(isEn ? n.subEn : n.subPt)}</span>
            </button>
          `).join('')}
        </div>

        <div class="sub-tile" style="border-color: rgba(56, 189, 248, 0.45);">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
            <h3 style="font-size:15px;">${esc(current.code)} · ${esc(current.title)} — ${esc(isEn ? current.subEn : current.subPt)}</h3>
            <span class="badge badge-cyan mono">${activePipelineStep + 1} / ${nodes.length}</span>
          </div>
          <div class="grid-3">
            <div>
              <p class="profile-item-lbl">${isEn ? 'Input' : 'Entrada'}</p>
              <p class="muted" style="color:var(--text);">${esc(isEn ? current.inEn : current.inPt)}</p>
            </div>
            <div>
              <p class="profile-item-lbl">${isEn ? 'What Happens Here' : 'O Que Acontece'}</p>
              <p class="muted" style="color:var(--text);">${esc(isEn ? current.whatEn : current.whatPt)}</p>
            </div>
            <div>
              <p class="profile-item-lbl">${isEn ? 'Verified Output' : 'Saída Verificada'}</p>
              <p class="muted" style="color:var(--text);">${esc(isEn ? current.outEn : current.outPt)}</p>
            </div>
          </div>
        </div>
      </article>
    `;
  }

  function renderSection05(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const steps = isEn
      ? [
          `[1/6] Verify DATASUS source availability & exact file bytes (${m.annualUf} ${m.annualYear} · ${m.monthsValidated}/12 competencies)`,
          `[2/6] Compute cryptographic SHA-256 checksum & block duplicate re-imports before touching raw .dbc files`,
          `[3/6] Stage 1 Residence Filter (MUNIC_RES = "314330"): ${m.annualRaw.toLocaleString()} raw MG rows -> ${m.annualMoc.toLocaleString()} MOC rows`,
          `[4/6] Stage 2 Pediatric Age Filter (0–17 via COD_IDADE): ${m.annualMoc.toLocaleString()} -> ${m.annualAccepted.toLocaleString()} accepted pediatric AIHs`,
          `[5/6] Stage 3–4 Date, ICD-10 & DIAS_PERM Checks: ${m.annualCapV.toLocaleString()} Chapter V primary AIHs · 0 unaccounted rows`,
          `[6/6] Write Execution Manifest (${m.latestExecutionId || 'verified'}), lock Mode 3 (2015–2025), and sync dashboard snapshot`
        ]
      : [
          `[1/6] Verifica disponibilidade no DATASUS e tamanho exato em bytes (${m.annualUf} ${m.annualYear} · ${m.monthsValidated}/12 competências)`,
          `[2/6] Calcula hash criptográfico SHA-256 e bloqueia duplicidades antes de armazenar os arquivos .dbc originais`,
          `[3/6] Etapa 1 Território (MUNIC_RES = "314330"): ${m.annualRaw.toLocaleString()} AIHs brutas de MG -> ${m.annualMoc.toLocaleString()} AIHs MOC`,
          `[4/6] Etapa 2 Faixa Etária 0–17 (COD_IDADE): ${m.annualMoc.toLocaleString()} -> ${m.annualAccepted.toLocaleString()} AIHs pediátricas aceitas`,
          `[5/6] Etapas 3–4 Datas, CID-10 e DIAS_PERM: ${m.annualCapV.toLocaleString()} AIHs Cap. V principais · 0 registros sem rastreio`,
          `[6/6] Grava Manifesto de Execução (${m.latestExecutionId || 'verificado'}), mantém Modo 3 bloqueado e sincroniza o painel estático`
        ];

    const shown = Math.max(1, Math.min(steps.length, guidedHarnessStep));

    return `
      <article class="codex-card accent">
        <p class="codex-eyebrow">${isEn ? '05 · Controlled Automation & Transparency' : '05 · Automação Controlada & Transparência'}</p>
        <h2 style="font-size:20px; margin-bottom:10px;">${isEn ? 'Extraction Harness — Guided Experience' : 'Extraction Harness — Experiência Guiada'}</h2>
        <p style="margin:0 0 14px; line-height:1.6;">
          ${isEn
            ? 'The Extraction Harness (HEALTH DATA ACQUISITION MANAGER) acts as a safety belt around data collection. Instead of downloading giant folders blindly, it enforces controlled acquisition, preserves original files untouched, verifies SHA-256 fingerprints, prevents duplicates, writes crash-safe manifests, and reconciles every excluded row.'
            : 'O Extraction Harness (HEALTH DATA ACQUISITION MANAGER) funciona como o cinto de segurança da coleta de dados. Em vez de baixar pastas inteiras sem critério, ele controla o escopo baixado, preserva arquivos originais intocados, valida assinaturas SHA-256, evita duplicidades, gera manifestos auditáveis e reconcilia cada registro excluído.'}
        </p>

        <div class="callout" style="margin-bottom:14px; border-color: rgba(245, 158, 11, 0.45);">
          <p class="callout-title">${isEn ? 'Important Architectural Boundary: GitHub Pages Is Static Client-Side' : 'Fronteira Técnica Importante: O GitHub Pages É Estático'}</p>
          <p class="muted" style="color:var(--text);">
            ${isEn
              ? 'This published website runs 100% in your browser. It NEVER runs Python on a server, NEVER connects directly to DATASUS FTP, and NEVER pretends to execute a real extraction inside the browser.'
              : 'Este site publicado funciona 100% no navegador. Ele NÃO executa Python no servidor, NÃO se conecta diretamente ao FTP do DATASUS e NÃO simula execuções falsas como se fossem reais.'}
          </p>
        </div>

        <h3 style="margin-bottom:8px;">${isEn ? 'Four Environments Clearly Separated' : 'Quatro Níveis Claramente Separados'}</h3>
        <div class="grid-2" style="margin-bottom:14px;">
          <div class="sub-tile">
            <span class="badge badge-primary" style="margin-bottom:6px;">1 · ${isEn ? 'Static Guided Demo' : 'Demonstração Estática'}</span>
            <p class="muted" style="color:var(--text);">${isEn ? 'Interactive browser walkthrough below so visitors can understand each step safely without downloading data.' : 'Simulação guiada abaixo no navegador para visitantes entenderem cada etapa sem disparar downloads.'}</p>
          </div>
          <div class="sub-tile">
            <span class="badge badge-cyan" style="margin-bottom:6px;">2 · ${isEn ? 'Audited Project Snapshot' : 'Snapshot Auditado do Projeto'}</span>
            <p class="muted" style="color:var(--text);">${isEn ? 'Verified summary generated locally from real Python runs on MG 2024 and embedded read-only into this site.' : 'Resumo real verificado gerado localmente pelo Python sobre MG 2024 e embarcado neste site.'}</p>
          </div>
          <div class="sub-tile">
            <span class="badge badge-success" style="margin-bottom:6px;">3 · ${isEn ? 'Imported Real Logs (.json/.jsonl)' : 'Logs Reais Importados (.json/.jsonl)'}</span>
            <p class="muted" style="color:var(--text);">${isEn ? 'Authorized users can load local execution logs in the Technical Workbench without overwriting the demo snapshot.' : 'Usuários podem importar arquivos reais gerados localmente no Painel Técnico sem apagar o snapshot auditado.'}</p>
          </div>
          <div class="sub-tile">
            <span class="badge badge-warning" style="margin-bottom:6px;">4 · ${isEn ? 'Actual Local Harness (Python CLI / Streamlit)' : 'Harness Local Real (Python CLI / Streamlit)'}</span>
            <p class="muted" style="color:var(--text);">${isEn ? 'Runs only on the researcher’s local computer (acquisition/cli.py or acquisition/app.py), keeping Mode 3 locked.' : 'Executa somente no computador local do pesquisador (acquisition/cli.py ou app.py), mantendo o Modo 3 bloqueado.'}</p>
          </div>
        </div>

        <div class="sub-tile">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
            <div>
              <strong>${isEn ? 'Guided Audited Walkthrough (MG 2024)' : 'Demonstração Guiada do Fluxo Auditado (MG 2024)'}</strong>
              <p class="muted">${isEn ? 'Mode shown: Controlled 12-Month Reference Year (Mode 3 2015–2025 stays LOCKED)' : 'Modo exibido: Coorte Controlada de 12 Meses (Modo 3 2015–2025 permanece BLOQUEADO)'}</p>
            </div>
            <div class="btn-row">
              <button type="button" id="execHarnessStepBtn" class="btn-primary">${isEn ? 'Advance Step' : 'Avançar Etapa'}</button>
              <button type="button" id="execHarnessResetBtn">${isEn ? 'Reset Demo' : 'Reiniciar Demo'}</button>
              <button type="button" id="execOpenTechHarnessBtn">${isEn ? 'Open Technical Harness Sandbox →' : 'Abrir Sandbox Técnico →'}</button>
            </div>
          </div>
          <div class="terminal-box" style="margin-top:4px;">
            ${steps.slice(0, shown).map(line => `<div style="margin-bottom:3px;">${esc(line)}</div>`).join('')}
          </div>
        </div>
      </article>
    `;
  }

  function renderSection06(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const series = m.annualMonthlySeries || [];
    const metricVals = series.filter(r => r.status === 'VALIDATED').map(r => Number(r[execMonthlyMetric] || 0));
    const maxMonthly = Math.max(1, ...metricVals);

    const ageTotalsAll = m.highlights && m.highlights.dominant_age_group_all_pediatric ? null : null;
    const ageOrder = ['< 1 year', '1 to 4 years', '5 to 9 years', '10 to 14 years', '15 to 17 years'];
    // Derive exact all-pediatric age totals from monthly_series so it stays 100% single-source!
    const allAgeSums = {};
    ageOrder.forEach(a => { allAgeSums[a] = 0; });
    series.forEach(row => {
      const ac = row.age_counts_all || {};
      ageOrder.forEach(a => { allAgeSums[a] += Number(ac[a] || 0); });
    });
    const maxAllAge = Math.max(1, ...ageOrder.map(a => allAgeSums[a]));
    const maxCapVAge = Math.max(1, ...ageOrder.map(a => Number((m.annualAgeTotalsCapV || {})[a] || 0)));

    const subgroups = m.annualSubgroups || [];
    const topCats = (((m.highlights || {}).overall_chapter_v_ranking || {}).categories_3char || []).slice(0, 6);
    const maxCat = Math.max(1, ...topCats.map(c => Number(c.count || 0)));

    const sec = m.annualSecondary || {};
    const secNonPrin = Math.max(1, Number(sec.total_non_chapter_v_primary_aihs || 5166));
    const xh = m.annualSelfHarm || {};

    const losCohorts = m.annualLosCohorts || {};
    const losSubgroups = m.annualLosSubgroups || [];
    const losCards = [
      losCohorts.all_accepted_aihs,
      losCohorts.principal_chapter_v,
      losSubgroups.find(s => s.subgroupKey === 'depressive_episodes'),
      losSubgroups.find(s => s.subgroupKey === 'mental_behavioral_disorders'),
      losCohorts.self_harm_without_chapter_v
    ].filter(c => c && c.mean_days !== null && c.mean_days !== undefined);
    const maxLosMean = Math.max(1, ...losCards.map(c => Number(c.mean_days || 0)));

    const metricLabelMap = {
      chapter_v_aihs: isEn ? 'Chapter V (F00–F99)' : 'Capítulo V (F00–F99)',
      depressive_episodes: isEn ? 'Depressive (F32–F33)' : 'Depressivos (F32–F33)',
      accepted_aihs: isEn ? 'All Pediatric (0–17)' : 'Total Pediátrico (0–17)'
    };

    return `
      <article class="codex-card accent">
        <p class="codex-eyebrow">${isEn ? '06 · Verified Analytical Evidence' : '06 · Resultados Analíticos Verificados'}</p>
        <h2 style="font-size:20px; margin-bottom:6px;">${isEn ? 'What We Found in the Validated 2024 Cohort' : 'O Que Encontramos na Coorte Validada de 2024'}</h2>
        <p class="muted" style="margin-bottom:14px;">
          ${isEn
            ? 'Every figure below counts accepted SUS inpatient admission authorizations (AIHs with unique N_AIH) for residents of Montes Claros (MG) aged 0–17—never unique patients or total community prevalence.'
            : 'Todos os números abaixo contam Autorizações de Internação Hospitalar (AIHs com N_AIH único) de residentes em Montes Claros (MG) com 0–17 anos — nunca pacientes únicos nem prevalência populacional total.'}
        </p>

        <div class="exec-kpi-strip" style="margin-bottom:16px;">
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Jan 2024 Initial Pilot' : 'Piloto Inicial (Jan/2024)'}</p>
            <p class="kpi-value mono">${m.pilotJanAccepted.toLocaleString()} <span class="muted" style="font-size:12px;">AIHs</span></p>
            <p class="muted">${isEn ? `From ${m.pilotJanRaw.toLocaleString()} MG rows (${m.pilotJanCapV} Cap. V)` : `De ${m.pilotJanRaw.toLocaleString()} registros MG (${m.pilotJanCapV} Cap. V)`}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? '2024 Accepted Pediatric (0–17)' : '2024 Pediátricas Aceitas (0–17)'}</p>
            <p class="kpi-value mono">${m.annualAccepted.toLocaleString()} <span class="muted" style="font-size:12px;">AIHs</span></p>
            <p class="muted">${isEn ? `From ${m.annualRaw.toLocaleString()} MG rows (${m.annualUniqueNaih.toLocaleString()} unique N_AIH)` : `De ${m.annualRaw.toLocaleString()} linhas MG (${m.annualUniqueNaih.toLocaleString()} N_AIH únicos)`}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Principal Chapter V (F00–F99)' : 'Capítulo V Principal (F00–F99)'}</p>
            <p class="kpi-value mono">${m.annualCapV.toLocaleString()} <span class="muted" style="font-size:12px;">AIHs</span></p>
            <p class="muted">${((m.annualCapV / Math.max(1, m.annualAccepted)) * 100).toFixed(1)}% ${isEn ? 'of 2024 pediatric AIHs' : 'das AIHs pediátricas 2024'}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? '2024 Validation Coverage' : 'Cobertura Validada 2024'}</p>
            <p class="kpi-value mono" style="color:var(--success);">${m.monthsValidated}/${m.monthsExpected}</p>
            <p class="muted">${isEn ? `Months validated (${m.covValidated}/${m.covTotal} of 2015–2025)` : `Meses validados (${m.covValidated}/${m.covTotal} de 2015–2025)`}</p>
          </div>
        </div>

        <div style="display:flex; flex-direction:column; gap:14px;">
          <!-- Chart 1: Monthly Distribution -->
          <div class="sub-tile exec-chart-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
              <div>
                <h3>${isEn ? 'Chart 1 · Monthly Admission Evolution (Jan–Dec 2024)' : 'Gráfico 1 · Distribuição Mensal das AIHs (Jan–Dez 2024)'}</h3>
                <p class="muted">${isEn ? 'Chapter V peaked in August and December (tied at 13 AIHs each); all pediatric admissions peaked in May (536 AIHs).' : 'O Capítulo V teve pico empatado em Agosto e Dezembro (13 AIHs cada); o total pediátrico 0–17 teve pico em Maio (536 AIHs).'}</p>
              </div>
              <div class="btn-row">
                ${['chapter_v_aihs', 'depressive_episodes', 'accepted_aihs'].map(k => `
                  <button type="button" class="filter-btn ${execMonthlyMetric === k ? 'active' : ''}" data-exec-chart-metric="${k}">${esc(metricLabelMap[k])}</button>
                `).join('')}
              </div>
            </div>
            ${chartMetaBarHtml(esc, isEn, {
              population: isEn ? 'Montes Claros/MG residents aged 0–17' : 'Residentes em Montes Claros/MG (0–17 anos)',
              period: `${m.annualYear}-01 .. ${m.annualYear}-12 (12/12 validated)`,
              unit: isEn ? 'AIH billing records (not unique patients)' : 'AIHs (não pacientes únicos)',
              denominator: execMonthlyMetric === 'accepted_aihs' ? `${m.annualAccepted.toLocaleString()} accepted 0–17 AIHs` : `${m.annualCapV} Chapter V AIHs`
            })}
            <div class="month-chart-mini">
              ${series.map(row => {
                const v = Number(row[execMonthlyMetric] || 0);
                const h = row.status === 'VALIDATED' ? Math.max(8, Math.round((v / maxMonthly) * 100)) : 6;
                const isPeak = row.status === 'VALIDATED' && v === maxMonthly;
                return `
                  <div class="month-mini-col" title="${esc(row.competency)}: ${v} AIHs">
                    <span class="mono" style="font-size:10.5px;">${v}</span>
                    <div class="month-mini-track"><div class="month-mini-bar ${isPeak ? 'peak' : ''}" style="height:${h}%"></div></div>
                    <span class="month-mini-lbl mono">${esc(isEn ? row.shortEn : row.shortPt)}</span>
                  </div>
                `;
              }).join('')}
            </div>
          </div>

          <!-- Chart 2 & 3: Age Distribution + Chapter V x Age -->
          <div class="grid-2">
            <div class="sub-tile exec-chart-card">
              <h3>${isEn ? 'Chart 2 · Age Profile: General vs. Chapter V' : 'Gráfico 2 · Faixa Etária: Geral vs. Capítulo V'}</h3>
              <p class="muted">${isEn ? 'Infants (<1 yr) lead general hospitalizations (34.2%), whereas adolescents aged 15–17 concentrate 64.3% of principal Chapter V AIHs.' : 'Menores de 1 ano lideram internações gerais (34,2%), enquanto adolescentes de 15–17 anos concentram 64,3% das AIHs principais do Capítulo V.'}</p>
              ${chartMetaBarHtml(esc, isEn, {
                population: isEn ? 'Accepted 0–17 inpatient AIHs' : 'AIHs aceitas (0–17 anos)',
                period: '2024 (12m)',
                unit: 'AIH records',
                denominator: `n=${m.annualAccepted.toLocaleString()} (all) / n=${m.annualCapV} (Cap. V)`
              })}
              <div style="display:flex; flex-direction:column; gap:8px;">
                ${ageOrder.map(a => {
                  const allC = allAgeSums[a] || 0;
                  const cvC = Number((m.annualAgeTotalsCapV || {})[a] || 0);
                  const pctAll = ((allC / Math.max(1, m.annualAccepted)) * 100).toFixed(1);
                  const pctCv = ((cvC / Math.max(1, m.annualCapV)) * 100).toFixed(1);
                  return `
                    <div>
                      <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:3px;">
                        <strong>${esc(isEn ? a : getAgeLabelPt(a))}</strong>
                        <span class="mono">${isEn ? 'All' : 'Geral'}: ${allC} (${pctAll}%) · Cap. V: ${cvC} (${pctCv}%)</span>
                      </div>
                      <div class="bar-bg sm" style="margin-bottom:3px;"><div class="hbar-fill" style="width:${Math.round((allC / maxAllAge) * 100)}%; background:var(--primary);"></div></div>
                      <div class="bar-bg sm"><div class="hbar-fill" style="width:${Math.round((cvC / maxCapVAge) * 100)}%; background:var(--cyan);"></div></div>
                    </div>
                  `;
                }).join('')}
              </div>
            </div>

            <div class="sub-tile exec-chart-card">
              <h3>${isEn ? 'Chart 3 · Chapter V Diagnostic Subgroups' : 'Gráfico 3 · Subgrupos Diagnósticos do Cap. V'}</h3>
              <p class="muted">${isEn ? 'Mutually exclusive primary ICD-10 groups show Depressive Episodes (F32–F33) represent nearly half (47.8%) of Chapter V inpatient records.' : 'Os subgrupos mutuamente exclusivos mostram que Episódios Depressivos (F32–F33) respondem por 47,8% das AIHs principais do Cap. V.'}</p>
              ${chartMetaBarHtml(esc, isEn, {
                population: isEn ? 'Principal Chapter V AIHs (0–17)' : 'AIHs com DIAG_PRINC no Cap. V',
                period: '2024 (12m)',
                unit: 'AIH records',
                denominator: `n=${m.annualCapV} Chapter V AIHs`
              })}
              <div style="display:flex; flex-direction:column; gap:10px;">
                ${subgroups.map(sg => `
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:3px;">
                      <span>${esc(isEn ? sg.labelEn : sg.labelPt)}</span>
                      <span class="mono"><strong>${sg.total}</strong> (${sg.pctOfChapterV}%)</span>
                    </div>
                    <div class="bar-bg sm"><div class="hbar-fill" style="width:${Math.round((sg.total / Math.max(1, m.annualCapV)) * 100)}%; background:${sg.subgroupKey === 'depressive_episodes' ? '#3b82f6' : sg.subgroupKey === 'mood_disorders' ? '#f59e0b' : '#14b8a6'};"></div></div>
                  </div>
                `).join('')}
              </div>
            </div>
          </div>

          <!-- Chart 4 & 5: Top ICD-10 Categories & Secondary + X60-X84 -->
          <div class="grid-2">
            <div class="sub-tile exec-chart-card">
              <h3>${isEn ? 'Chart 4 · Leading Chapter V Categories & Depressive Group' : 'Gráfico 4 · Principais Categorias CID-10 & Depressivos'}</h3>
              <p class="muted">${isEn ? 'F32 (Depressive episode) leads both overall (49 AIHs, 42.6%) and among adolescents 15–17 (34 AIHs, 45.9%). F33 (Recurrent depression) adds 6 AIHs.' : 'F32 (Episódio depressivo) lidera tanto no geral (49 AIHs, 42,6%) quanto na faixa de 15–17 anos (34 AIHs, 45,9%). F33 soma mais 6 AIHs.'}</p>
              ${chartMetaBarHtml(esc, isEn, {
                population: isEn ? 'Principal Chapter V AIHs (0–17)' : 'AIHs Cap. V Principal (0–17)',
                period: '2024 (12m)',
                unit: '3-char ICD-10 categories',
                denominator: `n=${m.annualCapV} Chapter V AIHs`
              })}
              <div style="display:flex; flex-direction:column; gap:7px;">
                ${topCats.map(c => `
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:2px;">
                      <span><strong class="mono">${esc(c.code)}</strong> · ${esc(isEn ? c.descEn : c.descPt)}</span>
                      <span class="mono">${c.count} (${c.pct}%)</span>
                    </div>
                    <div class="bar-bg sm"><div class="hbar-fill" style="width:${Math.round((c.count / maxCat) * 100)}%; background:var(--cyan);"></div></div>
                  </div>
                `).join('')}
              </div>
            </div>

            <div class="sub-tile exec-chart-card">
              <h3>${isEn ? 'Chart 5 · Secondary Chapter V & Independent X60–X84 Check' : 'Gráfico 5 · Diagnósticos Secundários & Dimensão X60–X84'}</h3>
              <p class="muted">${isEn ? 'Zero non-psychiatric AIHs carried a secondary Chapter V code across 9 active DIAGSEC fields. Independently, 3 pediatric AIHs carried secondary X60–X84 codes without Chapter V.' : 'Nenhuma das 5.166 AIHs sem Cap. V principal trouxe Cap. V secundário nos campos DIAGSEC1..9. Separadamente, 3 AIHs trouxeram códigos X60–X84 (Grupo B) sem Cap. V.'}</p>
              ${chartMetaBarHtml(esc, isEn, {
                population: isEn ? 'Non-Chapter-V AIHs & All Accepted AIHs' : 'AIHs não-Cap. V e Total Aceito',
                period: '2024 (12m)',
                unit: 'Unique AIHs',
                denominator: `n=${secNonPrin.toLocaleString()} (sec.) · n=${m.annualAccepted.toLocaleString()} (X60–X84)`
              })}
              <div style="display:flex; flex-direction:column; gap:8px;">
                <div>
                  <div style="display:flex; justify-content:space-between; font-size:12px;">
                    <span>${isEn ? 'Secondary Chapter V (F00–F99)' : 'Cap. V Secundário (F00–F99)'}</span>
                    <strong class="mono">${Number(sec.secondary_chapter_v_aih_count || 0)}</strong>
                  </div>
                  <div class="bar-bg sm"><div class="hbar-fill" style="width:0%;"></div></div>
                </div>
                <div>
                  <div style="display:flex; justify-content:space-between; font-size:12px;">
                    <span>${isEn ? 'Other non-Chapter-V secondary diagnosis' : 'Outro diagnóstico secundário não-Cap. V'}</span>
                    <strong class="mono">${Number(sec.secondary_non_chapter_v_count || 0).toLocaleString()} (${((Number(sec.secondary_non_chapter_v_count || 0) / secNonPrin) * 100).toFixed(1)}%)</strong>
                  </div>
                  <div class="bar-bg sm"><div class="hbar-fill" style="width:${Math.round((Number(sec.secondary_non_chapter_v_count || 0) / secNonPrin) * 100)}%; background:#14b8a6;"></div></div>
                </div>
                <div>
                  <div style="display:flex; justify-content:space-between; font-size:12px;">
                    <span>${isEn ? 'No secondary diagnosis recorded' : 'Sem diagnóstico secundário registrado'}</span>
                    <strong class="mono">${Number(sec.no_secondary_recorded_count || 0).toLocaleString()} (${((Number(sec.no_secondary_recorded_count || 0) / secNonPrin) * 100).toFixed(1)}%)</strong>
                  </div>
                  <div class="bar-bg sm"><div class="hbar-fill" style="width:${Math.round((Number(sec.no_secondary_recorded_count || 0) / secNonPrin) * 100)}%; background:#64748b;"></div></div>
                </div>
              </div>
              <div class="callout" style="margin-top:8px;">
                <p class="callout-title">${isEn ? `Independent X60–X84 Dimension: ${Number(xh.total_self_harm_aihs || 0)} AIHs (Group B)` : `Dimensão Separada X60–X84: ${Number(xh.total_self_harm_aihs || 0)} AIHs (Grupo B)`}</p>
                <p class="muted" style="color:var(--text);">
                  ${isEn
                    ? 'All 3 occurred as secondary X60–X84 codes without an associated Chapter V diagnosis. Intentional self-harm codes are NEVER equated automatically to suicide attempts.'
                    : 'Todas as 3 ocorreram em posição secundária sem diagnóstico associado do Capítulo V. Códigos X60–X84 NUNCA são equiparados automaticamente a tentativas de suicídio.'}
                </p>
              </div>
            </div>
          </div>

          <!-- Chart 6: Length of Stay (DIAS_PERM) -->
          <div class="sub-tile exec-chart-card">
            <h3>${isEn ? 'Chart 6 · Length of Hospital Stay (DIAS_PERM · Validated Records)' : 'Gráfico 6 · Tempo de Permanência Hospitalar (DIAS_PERM · Dados Validados)'}</h3>
            <p class="muted">${isEn ? 'Mean and median billing stay duration across validated cohorts. Same-day discharges (0 days) and clinical outliers are preserved transparently.' : 'Média e mediana de dias de permanência por coorte validada. Altas no mesmo dia (0 dia) e extremos são preservados integralmente.'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: isEn ? 'Accepted 0–17 inpatient AIHs with non-null DIAS_PERM' : 'AIHs aceitas 0–17 com DIAS_PERM válido',
              period: '2024 (12m)',
              unit: 'Administrative stay days (DIAS_PERM)',
              denominator: `${m.annualAccepted.toLocaleString()} / ${m.annualAccepted.toLocaleString()} valid (0 missing)`
            })}
            <div style="display:flex; flex-direction:column; gap:8px;">
              ${losCards.map(c => `
                <div>
                  <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; font-size:12px; margin-bottom:2px;">
                    <span><strong>${esc(isEn ? c.labelEn : c.labelPt)}</strong> (n=${c.valid_los_count})</span>
                    <span class="mono">${isEn ? 'Mean' : 'Média'}: <strong>${c.mean_days}d</strong> · ${isEn ? 'Median' : 'Mediana'}: ${c.median_days}d [${c.min_days}–${c.max_days}d]</span>
                  </div>
                  <div class="bar-bg sm"><div class="hbar-fill" style="width:${Math.round((Number(c.mean_days || 0) / maxLosMean) * 100)}%; background:var(--success);"></div></div>
                </div>
              `).join('')}
            </div>
          </div>
        </div>
      </article>
    `;
  }

  function renderSection07(ctx, m) {
    const { isEn } = ctx;
    const cards = [
      {
        titleEn: '1. AIH Records ≠ Unique Patients',
        titlePt: '1. Registros de AIH ≠ Pacientes Únicos',
        bodyEn: `An AIH is an administrative hospital billing authorization (N_AIH + IDENT). A prolonged stay or transfer can produce more than one AIH; therefore ${m.annualAccepted.toLocaleString()} AIHs never equal ${m.annualAccepted.toLocaleString()} distinct individuals.`,
        bodyPt: `AIH é uma unidade administrativa de faturamento hospitalar (N_AIH + IDENT). Permanências prolongadas ou transferências podem gerar mais de uma AIH; logo, ${m.annualAccepted.toLocaleString()} AIHs não equivalem a ${m.annualAccepted.toLocaleString()} crianças ou adolescentes únicos.`
      },
      {
        titleEn: '2. Longitudinal Readmission Limits',
        titlePt: '2. Limites para Medir Reinternações',
        bodyEn: 'Public anonymized RD microdata lack a persistent patient key across hospitalizations. Consequently, this project does NOT compute individual readmission rates.',
        bodyPt: 'Os microdados públicos anonimizados (RD) não possuem chave longitudinal persistente de paciente. Por rigor científico, este projeto NÃO calcula taxas individuais de reinternação.'
      },
      {
        titleEn: '3. Hospitalizations ≠ Outpatient or Total Demand',
        titlePt: '3. Internações ≠ Demanda Ambulatorial ou Total',
        bodyEn: 'SIH/SUS captures inpatient admissions billed to SUS—not community prevalence, CAPS care, school demand, or primary healthcare visits.',
        bodyPt: 'O SIH/SUS registra apenas internações hospitalares faturadas ao SUS — não reflete prevalência comunitária, atendimentos no CAPS, ambulatórios ou atenção primária.'
      },
      {
        titleEn: '4. Intentional Self-Harm (X60–X84) ≠ Suicide Attempt',
        titlePt: '4. Códigos X60–X84 ≠ Tentativa de Suicídio',
        bodyEn: 'Administrative external-cause coding alone cannot verify clinical intent. X60–X84 records are isolated as an independent dimension and never automatically equated to suicide attempts.',
        bodyPt: 'A codificação administrativa isolada não comprova intencionalidade clínica. Registros X60–X84 são isolados em dimensão separada e jamais equiparados automaticamente a tentativas de suicídio.'
      },
      {
        titleEn: '5. Incomplete 2015–2025 Historical Series',
        titlePt: '5. Série Histórica 2015–2025 Ainda Incompleta',
        bodyEn: `Currently ${m.covValidated}/${m.covTotal} monthly competencies (all 12 months of ${m.annualYear}) are validated; ${m.covPending}/${m.covTotal} competencies (2015–2023 and 2025) remain explicitly pending verification.`,
        bodyPt: `Atualmente ${m.covValidated}/${m.covTotal} competências mensais (os 12 meses de ${m.annualYear}) estão validadas; ${m.covPending}/${m.covTotal} competências (2015–2023 e 2025) seguem explicitamente pendentes.`
      },
      {
        titleEn: '6. Strictly Non-Clinical Scope',
        titlePt: '6. Escopo Estritamente Não Clínico',
        bodyEn: 'This platform supports epidemiological data engineering, education, and transparency—never clinical triage, medical diagnosis, or individual care decisions.',
        bodyPt: 'Esta plataforma apoia engenharia de dados, ensino e transparência metodológica — nunca triagem clínica, diagnóstico médico ou decisão terapêutica individual.'
      }
    ];

    return `
      <article class="codex-card accent">
        <p class="codex-eyebrow">${isEn ? '07 · Scientific Honesty & Safeguards' : '07 · Rigor Científico & Transparência'}</p>
        <h2 style="font-size:20px; margin-bottom:10px;">${isEn ? 'Limitations and Methodological Transparency' : 'Limitações e Transparência Metodológica'}</h2>
        <div class="grid-2">
          ${cards.map(c => `
            <div class="sub-tile">
              <h3 style="margin-bottom:6px; color:var(--warning);">${isEn ? c.titleEn : c.titlePt}</h3>
              <p class="muted" style="color:var(--text);">${isEn ? c.bodyEn : c.bodyPt}</p>
            </div>
          `).join('')}
        </div>
      </article>
    `;
  }

  function renderSection08(ctx, m) {
    const { isEn } = ctx;
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    return `
      <article class="codex-card accent">
        <p class="codex-eyebrow">${isEn ? '08 · Honest Roadmap & Next Steps' : '08 · Roteiro Real & Próximos Passos'}</p>
        <h2 style="font-size:20px; margin-bottom:10px;">${isEn ? "What's Built, What's Pending & What Remains Locked" : 'O Que Está Pronto, O Que Falta e O Que Segue Bloqueado'}</h2>
        <div class="status-lane-grid" style="margin-bottom:16px;">
          <div class="sub-tile">
            <span class="badge badge-success" style="margin-bottom:8px;">${isEn ? 'COMPLETED & VALIDATED' : 'CONCLUÍDO & VALIDADO'}</span>
            <ul class="portal-list" style="color:var(--text);">
              <li>${isEn ? `Single-month pilot RDMG2401 (${m.pilotJanAccepted} AIHs) & controlled ${m.annualYear} 12-month cohort (${m.annualAccepted.toLocaleString()} AIHs)` : `Piloto RDMG2401 (${m.pilotJanAccepted} AIHs) e coorte controlada de 12 meses de ${m.annualYear} (${m.annualAccepted.toLocaleString()} AIHs)`}</li>
              <li>${isEn ? 'Extraction Harness CLI, Streamlit UI, SHA-256 duplicate guard & reconciliation manifests' : 'Harness CLI, interface Streamlit, verificação SHA-256 e manifestos auditáveis'}</li>
              <li>${isEn ? `${cfg.automatedTestCount || 44} automated Pytest checks, security audit scanner & SHA-256 project manifest` : `${cfg.automatedTestCount || 44} testes automatizados Pytest, auditoria de segurança e manifesto SHA-256`}</li>
            </ul>
          </div>
          <div class="sub-tile">
            <span class="badge badge-cyan" style="margin-bottom:8px;">${isEn ? 'IMPLEMENTED (AWAITING LIVE DB)' : 'IMPLEMENTADO (AGUARDANDO BANCO ATIVO)'}</span>
            <ul class="portal-list" style="color:var(--text);">
              <li>${isEn ? 'Relational star schema & analytical SQL scripts (sql/schema.sql, sql/epidemiological_queries.sql) ready for database loading' : 'Schema relacional e queries SQL (sql/schema.sql, sql/epidemiological_queries.sql) prontos para carga em banco ativo'}</li>
              <li>${isEn ? 'Temporal coverage audit matrix across all 132 competencies (2015–2025)' : 'Matriz de auditoria temporal das 132 competências (2015–2025)'}</li>
            </ul>
          </div>
          <div class="sub-tile">
            <span class="badge badge-warning" style="margin-bottom:8px;">${isEn ? 'PENDING VALIDATION' : 'PENDENTE DE VALIDAÇÃO'}</span>
            <ul class="portal-list" style="color:var(--text);">
              <li>${isEn ? `${m.covPending} historical monthly competencies (2015–2023 & 2025 consolidation check)` : `${m.covPending} competências históricas (2015–2023 e verificação de cobertura de 2025)`}</li>
              <li>${isEn ? 'Official Manual Técnico Operacional SIH/SUS cross-check for remaining IDENT code subtypes' : 'Conferência documental do Manual Técnico Operacional SIH/SUS para subtipos completos de IDENT'}</li>
              <li>${isEn ? 'Interactive Power BI (.pbix) report layer after multi-year validation' : 'Painel Power BI (.pbix) planejado após consolidação histórica'}</li>
            </ul>
          </div>
          <div class="sub-tile">
            <span class="badge badge-danger" style="margin-bottom:8px;">${isEn ? 'INTENTIONALLY LOCKED (GOVERNANCE)' : 'BLOQUEADO INTENCIONALMENTE (GOVERNANÇA)'}</span>
            <ul class="portal-list" style="color:var(--text);">
              <li>${isEn ? 'Mode 3 full historical batch extraction (2015–2025) stays disabled until formal post-pilot YAML + CLI confirmation.' : 'Modo 3 (série completa 2015–2025) segue desativado por padrão até autorização explícita em YAML e CLI.'}</li>
              <li>${isEn ? 'Client-side web UI can never unlock or trigger real DATASUS FTP extraction.' : 'A interface web estática nunca pode desbloquear nem disparar downloads reais no FTP do DATASUS.'}</li>
            </ul>
          </div>
        </div>

        <div class="btn-row">
          <button type="button" id="execSwitchToTechBtn" class="btn-primary">${isEn ? 'Explore 02 — Technical Analysis (Full Workbench) →' : 'Explorar 02 — Análise Técnica (Workbench Completo) →'}</button>
          <button type="button" id="execBackCoverBtn">${isEn ? '← Return to Project Cover' : '← Voltar à Capa do Projeto'}</button>
        </div>
      </article>
    `;
  }

  function renderExecutiveJourney(ctx) {
    const m = global.getSharedVerifiedMetrics(ctx.snap);
    let html = '';
    switch (ctx.sectionId) {
      case 'exec-01': html = renderSection01(ctx, m); break;
      case 'exec-02': html = renderSection02(ctx, m); break;
      case 'exec-03': html = renderSection03(ctx, m); break;
      case 'exec-04': html = renderSection04(ctx, m); break;
      case 'exec-05': html = renderSection05(ctx, m); break;
      case 'exec-06': html = renderSection06(ctx, m); break;
      case 'exec-07': html = renderSection07(ctx, m); break;
      case 'exec-08': html = renderSection08(ctx, m); break;
      default: html = renderSection01(ctx, m);
    }

    ctx.mountEl.innerHTML = html;

    ctx.mountEl.querySelectorAll('[data-pipe-idx]').forEach(btn => {
      btn.addEventListener('click', () => {
        activePipelineStep = Number(btn.dataset.pipeIdx) || 0;
        renderExecutiveJourney(ctx);
      });
    });

    const stepBtn = document.getElementById('execHarnessStepBtn');
    if (stepBtn) {
      stepBtn.addEventListener('click', () => {
        guidedHarnessStep = guidedHarnessStep >= 6 ? 1 : guidedHarnessStep + 1;
        renderExecutiveJourney(ctx);
      });
    }
    const resetBtn = document.getElementById('execHarnessResetBtn');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        guidedHarnessStep = 1;
        renderExecutiveJourney(ctx);
      });
    }
    const openTechHarness = document.getElementById('execOpenTechHarnessBtn');
    if (openTechHarness) {
      openTechHarness.addEventListener('click', () => global.__openExperience('technical', 'harness'));
    }

    ctx.mountEl.querySelectorAll('[data-exec-chart-metric]').forEach(btn => {
      btn.addEventListener('click', () => {
        execMonthlyMetric = btn.dataset.execChartMetric;
        renderExecutiveJourney(ctx);
      });
    });

    const switchTech = document.getElementById('execSwitchToTechBtn');
    if (switchTech) {
      switchTech.addEventListener('click', () => global.__openExperience('technical', 'overview'));
    }
    const backCover = document.getElementById('execBackCoverBtn');
    if (backCover) {
      backCover.addEventListener('click', () => global.__openExperience('cover'));
    }
  }

  global.EXECUTIVE_SECTIONS = EXECUTIVE_SECTIONS;
  global.renderExecutiveJourney = renderExecutiveJourney;
})(window);

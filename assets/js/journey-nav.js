/* ==========================================================================
   Experience Orchestrator: Cover Entry, Executive & Technical Navigation,
   RPG-Inspired Bottom Journey Bar, Breadcrumbs & Scroll Reading Progress
   ========================================================================== */
(function (global) {
  'use strict';

  const TECH_SECTIONS = [
    { id: 'overview', en: '01. Overview & Roadmap', pt: '01. Visão Geral & Roteiro' },
    { id: 'guide', en: '02. Full Scope (README)', pt: '02. Escopo Completo (README)' },
    { id: 'checklist', en: '03. Checklists (4 Weeks)', pt: '03. Checklists (4 Semanas)' },
    { id: 'method', en: '04. Rigor, Reproducibility & Fields', pt: '04. Rigor, Reprodutibilidade & Campos' },
    { id: 'notes', en: '05. Notebook & Execution Logs', pt: '05. Diário & Logs de Bordo' },
    { id: 'deliverables', en: '06. Deliverables & Sources', pt: '06. Entregáveis & Fontes' },
    { id: 'analytics', en: '07. Epidemiological Analytics', pt: '07. Expansão Epidemiológica' },
    { id: 'harness', en: '08. Harness Demo & Real Logs', pt: '08. Harness Demo & Logs Reais' }
  ];

  let visitedExecSections = { 'exec-01': true };
  let mobileDrawerOpen = false;

  function renderCoverView(ctx) {
    const coverEl = document.getElementById('view-cover');
    if (!coverEl) return;
    const { isEn, escapeHtml: esc, state, snap } = ctx;
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    const m = global.getSharedVerifiedMetrics(snap);
    const covPct = Math.round((m.covValidated / Math.max(1, m.covTotal)) * 100);

    const originText = cfg.projectOriginConception
      ? esc(cfg.projectOriginConception)
      : (isEn
          ? `Conception month/year pending confirmation · Earliest Git commit recorded: ${cfg.firstGitCommitDate} (Dec 2026)`
          : `Mês/ano de concepção pendente de confirmação · Primeiro commit Git registrado: ${cfg.firstGitCommitDate} (Dez 2026)`);

    coverEl.innerHTML = `
      <div class="cover-topbar">
        <div class="badges" style="margin-bottom:0;">
          <span class="badge badge-cyan mono">${esc(cfg.releaseVersion || 'v2.5.0')}</span>
          <span class="badge badge-muted">${esc(isEn ? cfg.ownershipEn : cfg.ownershipPt)}</span>
        </div>
        <div class="btn-row">
          <div class="lang-switch" role="group" aria-label="Language">
            <button type="button" id="coverLangEnBtn" class="${state.lang === 'en' ? 'active' : ''}">EN</button>
            <button type="button" id="coverLangPtBtn" class="${state.lang === 'pt' ? 'active' : ''}">PT-BR</button>
          </div>
          <button type="button" id="coverThemeBtn">${state.theme === 'dark' ? (isEn ? '☀️ Light' : '☀️ Claro') : (isEn ? '🌙 Dark' : '🌙 Escuro')}</button>
          <a href="${esc(cfg.repoUrl)}" target="_blank" rel="noopener noreferrer" style="text-decoration:none;">
            <button type="button">GitHub ↗</button>
          </a>
        </div>
      </div>

      <section class="cover-hero">
        <p class="codex-eyebrow">${isEn ? 'PUBLIC HEALTH DATA ENGINEERING & ANALYTICAL PLATFORM' : 'PLATAFORMA DE ENGENHARIA E CIÊNCIA DE DADOS EM SAÚDE PÚBLICA'}</p>
        <h1 class="cover-title">${esc(cfg.officialTitle)}</h1>
        <p class="cover-subtitle">${esc(isEn ? cfg.subtitleEn : cfg.subtitlePt)}</p>
        <p class="cover-lead">
          ${isEn
            ? 'An open, auditable research infrastructure transforming Brazilian public hospitalization microdata (DATASUS / SIH-SUS) into reconciled pediatric and adolescent mental-health evidence for Montes Claros, MG (2015–2025 scope).'
            : 'Infraestrutura aberta e auditável que transforma microdados públicos de internação hospitalar do SUS (DATASUS / SIH-SUS) em evidências reconciliadas sobre saúde mental infantojuvenil (0–17 anos) em Montes Claros, MG (escopo 2015–2025).'}
        </p>

        <div class="cover-meta-strip">
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Project Creator' : 'Idealizador & Autor'}</p>
            <p class="profile-item-val">${esc(cfg.creatorName)}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Ownership' : 'Natureza do Projeto'}</p>
            <p class="profile-item-val">${esc(isEn ? cfg.ownershipEn : cfg.ownershipPt)}</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Documented Release' : 'Versão Documentada'}</p>
            <p class="profile-item-val mono">${esc(cfg.releaseVersion)} · ${cfg.automatedTestCount || 44} tests</p>
          </div>
          <div class="sub-tile">
            <p class="profile-item-lbl">${isEn ? 'Verified Cohort Basis' : 'Base Validada Atual'}</p>
            <p class="profile-item-val mono">${m.annualYear} (12m · ${m.annualAccepted.toLocaleString()} AIHs)</p>
          </div>
        </div>
      </section>

      <section class="cover-mid-grid">
        <div class="codex-card">
          <p class="codex-eyebrow">${isEn ? 'Developer Presentation' : 'Apresentação do Desenvolvedor'}</p>
          <h2 style="font-size:17px; margin-bottom:4px;">${esc(cfg.creatorName)} <span class="muted mono" style="font-size:12px;">(@${esc(cfg.creatorHandle)})</span></h2>
          <p class="muted" style="margin-top:6px; color:var(--text);">${esc(isEn ? cfg.positioningEn : cfg.positioningPt)}</p>
          <div class="profile-rows">
            <div class="sub-tile">
              <p class="profile-item-lbl">${isEn ? 'Professional Background' : 'Experiência Profissional'}</p>
              <p class="profile-item-val">${esc(isEn ? cfg.backgroundEn : cfg.backgroundPt)}</p>
            </div>
            <div class="sub-tile">
              <p class="profile-item-lbl">${isEn ? 'Academic Status' : 'Status Acadêmico'}</p>
              <p class="profile-item-val">${esc(isEn ? cfg.academicStatusEn : cfg.academicStatusPt)}</p>
            </div>
            <div class="sub-tile">
              <p class="profile-item-lbl">${isEn ? 'Education' : 'Formação'}</p>
              <p class="profile-item-val">${esc(isEn ? cfg.educationEn : cfg.educationPt)}</p>
            </div>
            ${cfg.age ? `
              <div class="sub-tile">
                <p class="profile-item-lbl">${isEn ? 'Age' : 'Idade'}</p>
                <p class="profile-item-val">${esc(cfg.age)}</p>
              </div>
            ` : ''}
            <div class="sub-tile" ${!cfg.age ? '' : ''}>
              <p class="profile-item-lbl">${isEn ? 'Project Origin' : 'Origem do Projeto'}</p>
              <p class="profile-item-val" style="font-size:12px;">${originText}</p>
            </div>
          </div>
        </div>

        <div class="release-banner">
          <div>
            <span class="badge badge-warning mono">${isEn ? 'STATUS INDICATOR' : 'INDICADOR DE CONCLUSÃO'}</span>
            <h2 class="release-title">FINAL PROJECT RELEASE<br /><span style="color:var(--warning);">COMING SOON</span></h2>
            <p class="muted" style="color:var(--text); margin-top:6px;">
              ${isEn
                ? 'Final consolidation of the analytical and engineering workflow.'
                : 'Consolidação final do fluxo analítico e de engenharia de dados.'}
            </p>
          </div>
          <div>
            <div class="progress-head" style="margin-bottom:5px;">
              <span>${isEn ? 'Validated Historical Coverage (2015–2025)' : 'Cobertura Histórica Validada (2015–2025)'}</span>
              <strong class="mono">${m.covValidated}/${m.covTotal} (${covPct}%)</strong>
            </div>
            <div class="bar-bg"><div class="bar-fill success" style="width:${Math.max(4, covPct)}%"></div></div>
            <p class="muted" style="margin-top:8px; font-size:12px;">
              ${isEn
                ? `2024 annual cohort (${m.monthsValidated}/12) validated. ${m.covPending} historical competencies & Mode 3 bulk extraction stay pending/locked.`
                : `Coorte anual 2024 (${m.monthsValidated}/12) validada. ${m.covPending} competências históricas e o Modo 3 permanecem pendentes/bloqueados.`}
            </p>
          </div>
        </div>
      </section>

      <section aria-label="${isEn ? 'Experience Directory' : 'Diretório de Experiências'}">
        <p class="codex-eyebrow">${isEn ? 'MAIN EXPERIENCE DIRECTORY · CHOOSE YOUR JOURNEY' : 'DIRETÓRIO PRINCIPAL · ESCOLHA SUA JORNADA'}</p>
        <div class="directory-grid">
          <div class="portal-card">
            <div>
              <div class="portal-num">
                <span>01 — EXECUTIVE ANALYSIS</span>
                <span class="badge badge-cyan">${isEn ? 'Guided & Accessible' : 'Guiada & Acessível'}</span>
              </div>
              <h2 style="font-size:19px; margin:8px 0 6px;">${isEn ? 'Executive Analysis & Public Results' : 'Análise Executiva & Resultados'}</h2>
              <p class="muted" style="margin-bottom:10px;">
                ${isEn
                  ? 'Built for healthcare managers, evaluators, students, and non-technical visitors seeking clear answers without code jargon.'
                  : 'Ideal para gestores, avaliadores, estudantes e leitores de qualquer área que querem entender o projeto e os resultados sem jargão de código.'}
              </p>
              <ul class="portal-list">
                <li>${isEn ? 'Plain-language project story, public-health gap & DATASUS origin' : 'Contexto em saúde pública, problema resolvido e origem DATASUS'}</li>
                <li>${isEn ? 'Interactive 6-stage pipeline & guided Extraction Harness walkthrough' : 'Diagrama interativo de 6 etapas e experiência guiada do Extraction Harness'}</li>
                <li>${isEn ? '6 visual analytical charts + clear limitations & honest roadmap' : '6 gráficos analíticos contextualizados + limitações metodológicas e roteiro'}</li>
              </ul>
            </div>
            <button type="button" id="enterExecBtn" class="btn-primary portal-cta">
              ${isEn ? 'Open 01 — Executive Analysis →' : 'Acessar 01 — Análise Executiva →'}
            </button>
          </div>

          <div class="portal-card">
            <div>
              <div class="portal-num">
                <span>02 — TECHNICAL ANALYSIS</span>
                <span class="badge badge-success">${isEn ? 'Full Engineering Codex' : 'Workbench Completo'}</span>
              </div>
              <h2 style="font-size:19px; margin:8px 0 6px;">${isEn ? 'Technical Analysis & Engineering Workbench' : 'Análise Técnica & Engenharia de Dados'}</h2>
              <p class="muted" style="margin-bottom:10px;">
                ${isEn
                  ? 'Full depth for developers, data engineers, recruiters, and researchers: ETL audit, SQL, checklists, logs, analytics, and Harness sandbox.'
                  : 'Profundidade completa para recrutadores técnicos, engenheiros de dados e pesquisadores: ETL, checklists, diário, expansão epidemiológica e Harness.'}
              </p>
              <ul class="portal-list">
                <li>${isEn ? 'README technical brief, 4-week study roadmap & 10+3 SIH/SUS field dictionary' : 'Escopo README completo, checklists semanais e dicionário de 10+3 campos'}</li>
                <li>${isEn ? 'Chapter V × Age cross-tabulations, DIAGSEC1..9, X60–X84 & DIAS_PERM analytics' : 'Cruzamentos Cap. V × Idade, DIAGSEC1..9, X60–X84 e tempo de permanência'}</li>
                <li>${isEn ? 'Live Harness Sandbox, real .json/.jsonl log import, backup & A4 PDF print' : 'Harness Demo, importação de logs reais .json/.jsonl, backup e PDF A4'}</li>
              </ul>
            </div>
            <button type="button" id="enterTechBtn" class="portal-cta">
              ${isEn ? 'Open 02 — Technical Analysis →' : 'Acessar 02 — Análise Técnica →'}
            </button>
          </div>
        </div>
      </section>

      <footer class="codex-card site-footer">
        <span><strong>© 2026 ${esc(cfg.creatorName)} (${esc(cfg.creatorHandle)}) · ${esc(isEn ? cfg.ownershipEn : cfg.ownershipPt)} · Apache-2.0</strong></span>
        <span class="btn-row">
          <span class="badge badge-muted mono">${esc(cfg.releaseVersion)} · DEMO / AUDITED SNAPSHOT</span>
          <a href="${esc(cfg.repoUrl)}" target="_blank" rel="noopener noreferrer" style="color:var(--primary); font-weight:600; text-decoration:none;">GitHub ↗</a>
        </span>
      </footer>
    `;

    document.getElementById('coverLangEnBtn').addEventListener('click', () => {
      state.lang = 'en';
      ctx.saveState();
      ctx.renderAll();
    });
    document.getElementById('coverLangPtBtn').addEventListener('click', () => {
      state.lang = 'pt';
      ctx.saveState();
      ctx.renderAll();
    });
    document.getElementById('coverThemeBtn').addEventListener('click', () => {
      state.theme = state.theme === 'dark' ? 'light' : 'dark';
      ctx.saveState();
      ctx.renderAll();
    });
    document.getElementById('enterExecBtn').addEventListener('click', () => openExperience('executive', state.execSection || 'exec-01'));
    document.getElementById('enterTechBtn').addEventListener('click', () => openExperience('technical', state.activeTab || 'overview'));
  }

  function renderExecutiveShell(ctx) {
    const execEl = document.getElementById('view-executive');
    if (!execEl) return;
    const { isEn, escapeHtml: esc, state } = ctx;
    const sections = global.EXECUTIVE_SECTIONS || [];
    const currentId = sections.some(s => s.id === state.execSection) ? state.execSection : 'exec-01';
    visitedExecSections[currentId] = true;
    const curSec = sections.find(s => s.id === currentId) || sections[0];

    execEl.innerHTML = `
      <div class="exec-topbar">
        <div class="breadcrumb-trail">
          <button type="button" id="execTopBackCoverBtn">← ${isEn ? 'Project Cover' : 'Capa'}</button>
          <span>/</span>
          <strong>01 — ${isEn ? 'Executive Analysis' : 'Análise Executiva'}</strong>
          <span>/</span>
          <span>${esc(isEn ? curSec.en : curSec.pt)}</span>
        </div>
        <div class="btn-row">
          <div class="lang-switch" role="group" aria-label="Language">
            <button type="button" id="execLangEnBtn" class="${state.lang === 'en' ? 'active' : ''}">EN</button>
            <button type="button" id="execLangPtBtn" class="${state.lang === 'pt' ? 'active' : ''}">PT-BR</button>
          </div>
          <button type="button" id="execThemeBtn">${state.theme === 'dark' ? '☀️' : '🌙'}</button>
          <button type="button" id="execPrintBtn">🖨️ PDF</button>
          <button type="button" id="execTopToTechBtn" class="btn-primary">02 — ${isEn ? 'Technical' : 'Técnico'}</button>
        </div>
      </div>

      <div class="mobile-drawer-wrap codex-card" style="padding:12px 14px;">
        <button type="button" id="execMobileDrawerBtn" style="width:100%; justify-content:space-between;">
          <span>${isEn ? 'Sections (01–08)' : 'Seções (01–08)'}: <strong>${esc(isEn ? curSec.en : curSec.pt)}</strong></span>
          <span>${mobileDrawerOpen ? '▲' : '▼'}</span>
        </button>
        <div class="mobile-drawer-list ${mobileDrawerOpen ? '' : 'hidden'}" id="execMobileDrawerList">
          ${sections.map(s => `
            <button type="button" class="codex-nav-btn ${s.id === currentId ? 'active' : ''} ${visitedExecSections[s.id] ? 'visited' : ''}" data-exec-nav="${s.id}">
              <span>${esc(isEn ? s.en : s.pt)}</span>
              <span class="codex-nav-dot"></span>
            </button>
          `).join('')}
        </div>
      </div>

      <div class="exec-layout">
        <aside class="exec-sidebar" aria-label="${isEn ? 'Executive Codex Navigation' : 'Navegação Executiva'}">
          <p class="codex-eyebrow" style="margin-bottom:4px;">${isEn ? 'EXECUTIVE CODEX (01–08)' : 'CODEX EXECUTIVO (01–08)'}</p>
          ${sections.map(s => `
            <button type="button" class="codex-nav-btn ${s.id === currentId ? 'active' : ''} ${visitedExecSections[s.id] ? 'visited' : ''}" data-exec-nav="${s.id}">
              <span>${esc(isEn ? s.en : s.pt)}</span>
              <span class="codex-nav-dot"></span>
            </button>
          `).join('')}
          <div style="border-top:1px solid var(--border); margin-top:8px; padding-top:10px; display:flex; flex-direction:column; gap:6px;">
            <button type="button" id="execSideBackCoverBtn" style="width:100%; justify-content:center;">← ${isEn ? 'Return to Directory' : 'Voltar ao Diretório'}</button>
          </div>
        </aside>
        <section id="execContentMount" class="exec-content"></section>
      </div>
    `;

    const mountEl = document.getElementById('execContentMount');
    if (mountEl && global.renderExecutiveJourney) {
      global.renderExecutiveJourney({
        mountEl,
        sectionId: currentId,
        isEn,
        escapeHtml: esc,
        snap: ctx.snap
      });
    }

    document.getElementById('execTopBackCoverBtn').addEventListener('click', () => openExperience('cover'));
    document.getElementById('execSideBackCoverBtn').addEventListener('click', () => openExperience('cover'));
    document.getElementById('execTopToTechBtn').addEventListener('click', () => openExperience('technical', state.activeTab || 'overview'));
    document.getElementById('execLangEnBtn').addEventListener('click', () => { state.lang = 'en'; ctx.saveState(); ctx.renderAll(); });
    document.getElementById('execLangPtBtn').addEventListener('click', () => { state.lang = 'pt'; ctx.saveState(); ctx.renderAll(); });
    document.getElementById('execThemeBtn').addEventListener('click', () => { state.theme = state.theme === 'dark' ? 'light' : 'dark'; ctx.saveState(); ctx.renderAll(); });
    document.getElementById('execPrintBtn').addEventListener('click', () => global.print());

    const drawerBtn = document.getElementById('execMobileDrawerBtn');
    if (drawerBtn) {
      drawerBtn.addEventListener('click', () => {
        mobileDrawerOpen = !mobileDrawerOpen;
        renderExecutiveShell(ctx);
      });
    }

    execEl.querySelectorAll('[data-exec-nav]').forEach(btn => {
      btn.addEventListener('click', () => {
        mobileDrawerOpen = false;
        openExperience('executive', btn.dataset.execNav);
      });
    });
  }

  function renderTechContextBar(ctx) {
    const bar = document.getElementById('techContextBar');
    if (!bar) return;
    const { isEn, escapeHtml: esc, state } = ctx;
    const curId = state.activeTab || 'overview';
    const curTech = TECH_SECTIONS.find(s => s.id === curId) || TECH_SECTIONS[0];

    bar.innerHTML = `
      <div class="breadcrumb-trail">
        <button type="button" id="techBackCoverBtn">← ${isEn ? 'Project Cover' : 'Capa'}</button>
        <span>/</span>
        <strong>02 — ${isEn ? 'Technical Analysis' : 'Análise Técnica'}</strong>
        <span>/</span>
        <span>${esc(isEn ? curTech.en : curTech.pt)}</span>
      </div>
      <div class="btn-row">
        <button type="button" id="techToExecBtn">01 — ${isEn ? 'Switch to Executive View' : 'Ir para Visão Executiva'}</button>
      </div>
      <div class="tech-mobile-select-wrap">
        <select id="techMobileSectionSelect" class="tech-mobile-select" aria-label="${isEn ? 'Select technical module' : 'Selecionar módulo técnico'}">
          ${TECH_SECTIONS.map(s => `<option value="${esc(s.id)}" ${s.id === curId ? 'selected' : ''}>${esc(isEn ? s.en : s.pt)}</option>`).join('')}
        </select>
      </div>
    `;

    document.getElementById('techBackCoverBtn').addEventListener('click', () => openExperience('cover'));
    document.getElementById('techToExecBtn').addEventListener('click', () => openExperience('executive', state.execSection || 'exec-01'));
    const sel = document.getElementById('techMobileSectionSelect');
    if (sel) {
      sel.addEventListener('change', () => {
        if (global.__goTab) global.__goTab(sel.value);
      });
    }
  }

  function renderJourneyBottomBar(ctx) {
    const navBar = document.getElementById('journeyBottomBar');
    const scrollBar = document.getElementById('scrollReadingBar');
    if (!navBar) return;

    const { isEn, escapeHtml: esc, state } = ctx;
    const mode = state.viewMode || 'cover';

    if (mode === 'cover') {
      navBar.classList.add('hidden');
      if (scrollBar) scrollBar.classList.add('hidden');
      document.body.classList.remove('has-journey-bar');
      return;
    }

    navBar.classList.remove('hidden');
    if (scrollBar) scrollBar.classList.remove('hidden');
    document.body.classList.add('has-journey-bar');

    const list = mode === 'executive' ? (global.EXECUTIVE_SECTIONS || []) : TECH_SECTIONS;
    const curId = mode === 'executive' ? (state.execSection || 'exec-01') : (state.activeTab || 'overview');
    const idx = Math.max(0, list.findIndex(item => item.id === curId));
    const cur = list[idx] || list[0];
    const prev = idx > 0 ? list[idx - 1] : null;
    const next = idx < list.length - 1 ? list[idx + 1] : null;
    const pct = Math.round(((idx + 1) / Math.max(1, list.length)) * 100);

    navBar.innerHTML = `
      <div class="journey-bottom-inner">
        <div class="journey-status-meta">
          <div class="journey-status-top">
            <span class="badge badge-cyan mono">${mode === 'executive' ? '01 EXEC' : '02 TECH'} · ${String(idx + 1).padStart(2, '0')}/${String(list.length).padStart(2, '0')}</span>
            <span class="journey-sec-title">${esc(isEn ? cur.en : cur.pt)}</span>
          </div>
          <div class="journey-track-wrap">
            <span class="muted" style="font-size:11px; white-space:nowrap;">${isEn ? 'Navigation Progress' : 'Progresso na Navegação'}</span>
            <div class="journey-track"><div class="journey-track-fill" style="width:${pct}%"></div></div>
            <span class="mono" style="font-size:11px; color:var(--cyan);">${pct}%</span>
          </div>
        </div>
        <div class="journey-controls">
          <button type="button" id="journeyPrevBtn" ${prev ? '' : 'disabled'}>← ${isEn ? 'Previous' : 'Anterior'}</button>
          <button type="button" id="journeyDirBtn">${isEn ? 'Directory' : 'Diretório'}</button>
          <button type="button" id="journeyNextBtn" class="btn-primary" ${next ? '' : 'disabled'}>${isEn ? 'Next' : 'Próxima'} →</button>
        </div>
      </div>
    `;

    const prevBtn = document.getElementById('journeyPrevBtn');
    const dirBtn = document.getElementById('journeyDirBtn');
    const nextBtn = document.getElementById('journeyNextBtn');

    if (prevBtn && prev) {
      prevBtn.addEventListener('click', () => {
        if (mode === 'executive') openExperience('executive', prev.id);
        else if (global.__goTab) global.__goTab(prev.id);
      });
    }
    if (dirBtn) {
      dirBtn.addEventListener('click', () => openExperience('cover'));
    }
    if (nextBtn && next) {
      nextBtn.addEventListener('click', () => {
        if (mode === 'executive') openExperience('executive', next.id);
        else if (global.__goTab) global.__goTab(next.id);
      });
    }
  }

  function updateScrollBar() {
    const fill = document.getElementById('scrollReadingFill');
    if (!fill) return;
    const doc = document.documentElement;
    const scrollTop = global.scrollY || doc.scrollTop || 0;
    const maxScroll = Math.max(0, doc.scrollHeight - doc.clientHeight);
    const pct = maxScroll > 0 ? Math.min(100, Math.round((scrollTop / maxScroll) * 100)) : 0;
    fill.style.width = pct + '%';
  }

  function applyViewVisibility(mode) {
    const cover = document.getElementById('view-cover');
    const exec = document.getElementById('view-executive');
    const tech = document.getElementById('view-technical');
    if (cover) cover.classList.toggle('hidden', mode !== 'cover');
    if (exec) exec.classList.toggle('hidden', mode !== 'executive');
    if (tech) tech.classList.toggle('hidden', mode !== 'technical');
  }

  function openExperience(mode, sectionOrTab) {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    ctx.state.viewMode = mode;
    if (mode === 'executive' && sectionOrTab) {
      ctx.state.execSection = sectionOrTab;
    } else if (mode === 'technical' && sectionOrTab && global.__goTab) {
      ctx.state.activeTab = sectionOrTab;
    }
    ctx.saveState();
    applyViewVisibility(mode);
    if (mode === 'technical' && global.__goTab) {
      global.__goTab(ctx.state.activeTab || 'overview');
    }
    renderExperienceShell();
    global.scrollTo({ top: 0, behavior: 'auto' });
  }

  function renderExperienceShell() {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    const mode = ctx.state.viewMode || 'cover';
    applyViewVisibility(mode);
    if (mode === 'cover') renderCoverView(ctx);
    else if (mode === 'executive') renderExecutiveShell(ctx);
    else renderTechContextBar(ctx);
    renderJourneyBottomBar(ctx);
    updateScrollBar();
  }

  global.addEventListener('scroll', updateScrollBar, { passive: true });
  global.__openExperience = openExperience;
  global.__renderExperienceShell = renderExperienceShell;
})(window);

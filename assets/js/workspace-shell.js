/* ==========================================================================
   Unified Workspace Shell (v3.0.0)
   Orchestrates: Quantum Cover, GitHub-Settings Hierarchical Directory,
   Collapsible Desktop Sidebar, Mobile Slide-In Drawer, Breadcrumbs,
   Compact Topbar + Tools Menu, Global Search Modal & Vivid Data-Viz Views
   ========================================================================== */
(function (global) {
  'use strict';

  let toolsOpen = false;
  let searchOpen = false;
  let searchQuery = '';
  let searchFocusIdx = -1;
  let drawerOpen = false;
  let activePipelineIdx = 0;
  let guidedHarnessStep = 6;
  let customMonthlyMetric = 'chapter_v_aihs';

  const AGE_ORDER = ['< 1 year', '1 to 4 years', '5 to 9 years', '10 to 14 years', '15 to 17 years'];
  const AGE_COLORS = ['bar-cyan', 'bar-teal', 'bar-indigo', 'bar-amber', 'bar-violet'];
  const AGE_PT = {
    '< 1 year': 'Menores de 1 ano',
    '1 to 4 years': '1 a 4 anos',
    '5 to 9 years': '5 a 9 anos',
    '10 to 14 years': '10 a 14 anos',
    '15 to 17 years': '15 a 17 anos'
  };

  function getNavState(state) {
    if (!state.nav || typeof state.nav !== 'object') {
      state.nav = {
        activeRoute: 'cover',
        expandedFolders: ['cat-overview', 'cat-research'],
        sidebarCollapsed: false,
        lens: 'executive'
      };
    }
    if (!Array.isArray(state.nav.expandedFolders)) {
      state.nav.expandedFolders = ['cat-overview', 'cat-research'];
    }
    return state.nav;
  }

  function ensureParentExpanded(nav, routeId) {
    const catId = (global.WS_PARENT_CATEGORY || {})[routeId];
    const subId = (global.WS_PARENT_SUBFOLDER || {})[routeId];
    if (catId && !nav.expandedFolders.includes(catId)) nav.expandedFolders.push(catId);
    if (subId && !nav.expandedFolders.includes(subId)) nav.expandedFolders.push(subId);
  }

  function navigateTo(routeId, opts) {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    const nav = getNavState(ctx.state);
    const prevRoute = nav.activeRoute;
    const nextRoute = global.WS_NAV_HELPERS.resolveRoute(routeId, 'cover');

    if (global.WS_SCROLL_MANAGER && prevRoute !== nextRoute) {
      global.WS_SCROLL_MANAGER.rememberScroll(prevRoute);
    }

    nav.activeRoute = nextRoute;
    ensureParentExpanded(nav, nextRoute);

    const routeMeta = (global.WS_ROUTE_INDEX || {})[nextRoute];
    if (routeMeta) {
      if (routeMeta.lens === 'executive') nav.lens = 'executive';
      else if (routeMeta.lens === 'technical') nav.lens = 'technical';
      if (routeMeta.renderer && routeMeta.renderer.type === 'tab') {
        ctx.state.activeTab = routeMeta.renderer.tab;
        if (routeMeta.renderer.week) {
          ctx.state.activeNoteWeek = routeMeta.renderer.week;
        }
      }
    }

    drawerOpen = false;
    toolsOpen = false;
    searchOpen = false;
    if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(false);

    if (!opts || !opts.skipHashUpdate) {
      const targetHash = nextRoute === 'cover' ? '#cover' : `#${nextRoute}`;
      if (global.location.hash !== targetHash && global.history && global.history.pushState) {
        try { global.history.pushState(null, '', targetHash); } catch (e) { global.location.hash = targetHash; }
      }
    }

    ctx.saveState();
    ctx.renderAll();

    const anchor = (opts && opts.focusAnchor) || (routeMeta && routeMeta.renderer && routeMeta.renderer.focusAnchor) || null;
    if (global.WS_SCROLL_MANAGER) {
      global.WS_SCROLL_MANAGER.syncScrollOnNavigate(nextRoute, anchor, false);
      global.WS_SCROLL_MANAGER.enhanceHorizontalScroll(document.getElementById('wsMain'));
    }
  }

  function renderTreeHtml(ctx, nav) {
    const { isEn, escapeHtml: esc } = ctx;
    const active = nav.activeRoute;
    const expanded = new Set(nav.expandedFolders);

    return `
      <button type="button" class="tree-home-btn ${active === 'cover' ? 'active' : ''}" data-ws-route="cover">
        🏠 ${isEn ? 'Project Cover · Home' : 'Capa do Projeto · Início'}
      </button>
      ${(global.WS_CATEGORIES || []).map(cat => {
        const isCatOpen = expanded.has(cat.id);
        const catHasActive = cat.items.some(it => it.id === active || (it.children && it.children.some(c => c.id === active)));
        return `
          <div class="tree-folder ${catHasActive ? 'has-active' : ''}">
            <button type="button" class="tree-folder-btn" data-ws-folder="${esc(cat.id)}" aria-expanded="${isCatOpen ? 'true' : 'false'}">
              <span>${esc(isEn ? cat.en : cat.pt)}</span>
              <span>${isCatOpen ? '▾' : '▸'}</span>
            </button>
            <div class="tree-children ${isCatOpen ? '' : 'hidden'}">
              ${cat.items.map(item => {
                if (item.isSubfolder && Array.isArray(item.children)) {
                  const subOpen = expanded.has(item.id);
                  return `
                    <div>
                      <button type="button" class="tree-subfolder-btn" data-ws-folder="${esc(item.id)}" aria-expanded="${subOpen ? 'true' : 'false'}">
                        <span>📁 ${esc(isEn ? item.en : item.pt)}</span>
                        <span>${subOpen ? '▾' : '▸'}</span>
                      </button>
                      <div class="tree-subchildren ${subOpen ? '' : 'hidden'}">
                        ${item.children.map(ch => `
                          <button type="button" class="tree-item ${active === ch.id ? 'active' : ''}" data-ws-route="${esc(ch.id)}" ${active === ch.id ? 'aria-current="page"' : ''}>
                            <span>${esc(isEn ? ch.en : ch.pt)}</span>
                          </button>
                        `).join('')}
                      </div>
                    </div>
                  `;
                }
                return `
                  <button type="button" class="tree-item ${active === item.id ? 'active' : ''}" data-ws-route="${esc(item.id)}" ${active === item.id ? 'aria-current="page"' : ''}>
                    <span>${esc(isEn ? item.en : item.pt)}</span>
                  </button>
                `;
              }).join('')}
            </div>
          </div>
        `;
      }).join('')}
    `;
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

  function renderChartsGalleryHtml(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const series = m.annualMonthlySeries || [];
    const vals = series.filter(r => r.status === 'VALIDATED').map(r => Number(r[customMonthlyMetric] || 0));
    const maxM = Math.max(1, ...vals);
    const maxAllAge = Math.max(1, ...AGE_ORDER.map(a => m.annualAgeTotalsAll[a] || 0));
    const maxCapVAge = Math.max(1, ...AGE_ORDER.map(a => Number((m.annualAgeTotalsCapV || {})[a] || 0)));
    const subgroups = m.annualSubgroups || [];
    const topCats = (((m.highlights || {}).overall_chapter_v_ranking || {}).categories_3char || []).slice(0, 6);
    const maxCat = Math.max(1, ...topCats.map(c => Number(c.count || 0)));
    const sec = m.annualSecondary || {};
    const secNonPrin = Math.max(1, Number(sec.total_non_chapter_v_primary_aihs || 5166));
    const xh = m.annualSelfHarm || {};
    const losCohorts = m.annualLosCohorts || {};
    const losSubs = m.annualLosSubgroups || [];
    const losRows = [
      { ...losCohorts.all_accepted_aihs, barCls: 'bar-indigo' },
      { ...losCohorts.principal_chapter_v, barCls: 'bar-cyan' },
      { ...(losSubs.find(s => s.subgroupKey === 'depressive_episodes') || {}), barCls: 'bar-violet' },
      { ...(losSubs.find(s => s.subgroupKey === 'mental_behavioral_disorders') || {}), barCls: 'bar-teal' },
      { ...losCohorts.self_harm_without_chapter_v, barCls: 'bar-rose' }
    ].filter(c => c && c.mean_days !== null && c.mean_days !== undefined);
    const maxLos = Math.max(1, ...losRows.map(r => Number(r.mean_days || 0)));
    const metricLabels = {
      chapter_v_aihs: isEn ? 'Chapter V (F00–F99)' : 'Capítulo V (F00–F99)',
      depressive_episodes: isEn ? 'Depressive (F32–F33)' : 'Depressivos (F32–F33)',
      accepted_aihs: isEn ? 'All Pediatric (0–17)' : 'Total Pediátrico (0–17)'
    };

    return `
      <div style="display:flex; flex-direction:column; gap:14px;">
        <div class="q-card">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
            <div>
              <h3>${isEn ? '1. Monthly Evolution & Annual Closure (2024)' : '1. Evolução Mensal & Fechamento Anual (2024)'}</h3>
              <p class="muted">${isEn ? 'Peak Chapter V months: Aug & Dec tied (13 AIHs each, emerald). Overall pediatric peak: May (536).' : 'Picos do Capítulo V: Ago e Dez empatados (13 AIHs cada, em verde). Pico geral 0–17: Mai (536).'}</p>
            </div>
            <div class="btn-row">
              ${['chapter_v_aihs', 'depressive_episodes', 'accepted_aihs'].map(k => `<button type="button" class="filter-btn ${customMonthlyMetric === k ? 'active' : ''}" data-ws-monthly="${k}">${esc(metricLabels[k])}</button>`).join('')}
            </div>
          </div>
          ${chartMetaBarHtml(esc, isEn, {
            population: isEn ? 'Montes Claros/MG residents 0–17' : 'Residentes Montes Claros/MG 0–17',
            period: `${m.annualYear}-01 .. ${m.annualYear}-12 (12/12 validated)`,
            unit: 'AIHs (unique N_AIH)',
            denominator: customMonthlyMetric === 'accepted_aihs' ? `${m.annualAccepted.toLocaleString()} AIHs` : `${m.annualCapV} Cap. V AIHs`
          })}
          <div class="month-chart-mini">
            ${series.map(row => {
              const v = Number(row[customMonthlyMetric] || 0);
              const h = row.status === 'VALIDATED' ? Math.max(8, Math.round((v / maxM) * 100)) : 6;
              const isPeak = row.status === 'VALIDATED' && v === maxM;
              return `
                <div class="month-mini-col" title="${esc(row.competency)}: ${v} AIHs">
                  <span class="mono" style="font-size:10.5px; font-weight:700; color:${isPeak ? 'var(--viz-emerald)' : 'var(--text)'};">${v}</span>
                  <div class="month-mini-track"><div class="month-mini-bar ${isPeak ? 'peak' : ''}" style="height:${h}%"></div></div>
                  <span class="month-mini-lbl mono">${esc(isEn ? row.shortEn : row.shortPt)}</span>
                </div>
              `;
            }).join('')}
          </div>
        </div>

        <div class="grid-2">
          <div class="q-card">
            <h3>${isEn ? '2. Age Spectrum: General 0–17 vs. Chapter V' : '2. Espectro Etário: Geral 0–17 vs. Capítulo V'}</h3>
            <p class="muted">${isEn ? 'Infants (<1y) lead overall hospital admissions (34.2%), while ages 15–17 represent 64.3% of principal Chapter V records.' : 'Menores de 1 ano lideram internações gerais (34,2%), mas adolescentes de 15–17 concentram 64,3% do Cap. V.'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: '0–17 MOC',
              period: '2024 (12m)',
              unit: 'AIHs',
              denominator: `n=${m.annualAccepted.toLocaleString()} / n=${m.annualCapV}`
            })}
            <div style="display:flex; flex-direction:column; gap:8px;">
              ${AGE_ORDER.map((a, idx) => {
                const allC = m.annualAgeTotalsAll[a] || 0;
                const cvC = Number((m.annualAgeTotalsCapV || {})[a] || 0);
                return `
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:3px;">
                      <strong>${esc(isEn ? a : AGE_PT[a])}</strong>
                      <span class="mono">${allC.toLocaleString()} · Cap.V: <strong>${cvC}</strong> (${((cvC / Math.max(1, m.annualCapV)) * 100).toFixed(1)}%)</span>
                    </div>
                    <div class="bar-bg sm" style="margin-bottom:3px;"><div class="hbar-fill ${AGE_COLORS[idx]}" style="width:${Math.round((allC / maxAllAge) * 100)}%; opacity:0.55;"></div></div>
                    <div class="bar-bg sm"><div class="hbar-fill ${AGE_COLORS[idx]}" style="width:${Math.round((cvC / maxCapVAge) * 100)}%;"></div></div>
                  </div>
                `;
              }).join('')}
            </div>
          </div>

          <div class="q-card">
            <h3>${isEn ? '3. Chapter V Subgroups & Top Categories' : '3. Subgrupos do Cap. V & Principais CID-10'}</h3>
            <p class="muted">${isEn ? 'Depressive episodes (F32–F33 = 55 AIHs, 47.8%) and F329 (20 AIHs) lead inpatient mental-health records.' : 'Episódios depressivos (F32–F33 = 55 AIHs, 47,8%) e F329 (20 AIHs) lideram as internações.'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: 'Cap. V 0–17',
              period: '2024 (12m)',
              unit: 'AIHs',
              denominator: `n=${m.annualCapV}`
            })}
            <div style="display:flex; flex-direction:column; gap:7px; margin-bottom:10px;">
              ${subgroups.map(sg => `
                <div>
                  <div style="display:flex; justify-content:space-between; font-size:12px;">
                    <span>${esc(isEn ? sg.labelEn : sg.labelPt)}</span>
                    <strong class="mono">${sg.total} (${sg.pctOfChapterV}%)</strong>
                  </div>
                  <div class="bar-bg sm"><div class="hbar-fill ${sg.subgroupKey === 'depressive_episodes' ? 'bar-indigo' : sg.subgroupKey === 'mood_disorders' ? 'bar-amber' : 'bar-teal'}" style="width:${Math.round((sg.total / Math.max(1, m.annualCapV)) * 100)}%;"></div></div>
                </div>
              `).join('')}
            </div>
            <div style="border-top:1px dashed var(--border); padding-top:8px; display:flex; flex-direction:column; gap:6px;">
              ${topCats.slice(0, 4).map(c => `
                <div style="display:flex; justify-content:space-between; font-size:12px;">
                  <span><strong class="mono" style="color:var(--viz-cyan);">${esc(c.code)}</strong> · ${esc(isEn ? c.descEn : c.descPt)}</span>
                  <span class="mono">${c.count} (${c.pct}%)</span>
                </div>
                <div class="bar-bg sm"><div class="hbar-fill bar-cyan" style="width:${Math.round((c.count / maxCat) * 100)}%;"></div></div>
              `).join('')}
            </div>
          </div>
        </div>

        <div class="grid-2">
          <div class="q-card">
            <h3>${isEn ? '4. Secondary Cap. V & Independent X60–X84' : '4. Cap. V Secundário & Dimensão X60–X84'}</h3>
            <p class="muted">${isEn ? 'Zero non-psychiatric AIHs carried secondary Chapter V across DIAGSEC1..9. Three pediatric AIHs carried secondary X60–X84 (Group B, never equated to suicide attempt).' : 'Zero AIHs não psiquiátricas tiveram Cap. V secundário. Três AIHs tiveram X60–X84 secundário (Grupo B, nunca equiparado a tentativa de suicídio).'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: 'Non-Cap.V & All 0–17',
              period: '2024',
              unit: 'Unique AIHs',
              denominator: `n=${secNonPrin.toLocaleString()} / n=${m.annualAccepted.toLocaleString()}`
            })}
            <div style="display:flex; flex-direction:column; gap:8px;">
              <div>
                <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Secondary Cap. V (F00–F99)' : 'Cap. V Secundário'}</span><strong class="mono">${Number(sec.secondary_chapter_v_aih_count || 0)}</strong></div>
                <div class="bar-bg sm"><div class="hbar-fill bar-violet" style="width:0%;"></div></div>
              </div>
              <div>
                <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Other non-Cap. V secondary' : 'Outros diagn. secundários'}</span><strong class="mono">${Number(sec.secondary_non_chapter_v_count || 0)}</strong></div>
                <div class="bar-bg sm"><div class="hbar-fill bar-teal" style="width:${Math.round((Number(sec.secondary_non_chapter_v_count || 0) / secNonPrin) * 100)}%;"></div></div>
              </div>
              <div>
                <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Independent X60–X84 (Group B)' : 'X60–X84 Separado (Grupo B)'}</span><strong class="mono" style="color:var(--viz-rose);">${Number(xh.total_self_harm_aihs || 0)}</strong></div>
                <div class="bar-bg sm"><div class="hbar-fill bar-rose" style="width:6%;"></div></div>
              </div>
            </div>
          </div>

          <div class="q-card">
            <h3>${isEn ? '5. Length of Hospital Stay (DIAS_PERM)' : '5. Tempo de Permanência (DIAS_PERM)'}</h3>
            <p class="muted">${isEn ? '100% populated across 5,281 accepted AIHs (0 missing; 961 same-day 0-day stays preserved cleanly).' : '100% preenchido nas 5.281 AIHs aceitas (0 ausentes; 961 altas de 0 dia preservadas).'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: 'Accepted 0–17 AIHs',
              period: '2024 (12m)',
              unit: 'Stay days (DIAS_PERM)',
              denominator: `${m.annualAccepted.toLocaleString()} / ${m.annualAccepted.toLocaleString()} valid`
            })}
            <div style="display:flex; flex-direction:column; gap:8px;">
              ${losRows.map(c => `
                <div>
                  <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:2px;">
                    <span>${esc(isEn ? c.labelEn : c.labelPt)} (n=${c.valid_los_count})</span>
                    <span class="mono"><strong>${c.mean_days}d</strong> (${isEn ? 'med' : 'med'} ${c.median_days}d)</span>
                  </div>
                  <div class="bar-bg sm"><div class="hbar-fill ${c.barCls}" style="width:${Math.round((Number(c.mean_days || 0) / maxLos) * 100)}%;"></div></div>
                </div>
              `).join('')}
            </div>
          </div>
        </div>

        ${(() => {
          const plaus = m.annualPlausibility || {};
          const surv = m.annualSurveillance || {};
          const comp = surv.diagsec_completeness || {};
          const uiY = (surv.undetermined_intent_y10_y34 || {}).total_aihs || 0;
          const dpT = (surv.drug_poisoning_t36_t50 || {}).total_aihs || 0;
          const t63Excl = (surv.drug_poisoning_t36_t50 || {}).excluded_animal_venom_t63_count || 0;
          const flaggedN = Number(plaus.total_flagged_count || 0);
          const anomN = Number(plaus.anomaly_count || 0);
          const revN = Number(plaus.review_required_count || 0);
          const bars = [
            {
              lbl: isEn ? 'DIAGSEC1 Completeness (all 0–17)' : 'Completude DIAGSEC1 (geral 0–17)',
              valTxt: `${comp.diagsec1_filled || 0}/${comp.total_aihs || 5281} (${comp.diagsec1_pct || 0}%)`,
              pct: Math.min(100, Math.max(4, Number(comp.diagsec1_pct || 0))),
              cls: 'bar-cyan'
            },
            {
              lbl: isEn ? 'DIAGSEC1 in Trauma/Poisoning (S/T)' : 'DIAGSEC1 em Traumas/Intoxicações (S/T)',
              valTxt: `${comp.st_primary_with_diagsec1 || 0}/${comp.st_primary_total || 420} (${comp.st_primary_pct || 0}%)`,
              pct: Math.min(100, Math.max(4, Number(comp.st_primary_pct || 0))),
              cls: 'bar-teal'
            },
            {
              lbl: isEn ? `Drug Poisonings T36–T50 (excl. ${t63Excl} T63 venom)` : `Intoxicações Medicamentosas T36–T50 (excl. ${t63Excl} T63 peçonha)`,
              valTxt: `${dpT} AIHs`,
              pct: Math.min(100, Math.max(8, Math.round((dpT / 20) * 100))),
              cls: 'bar-indigo'
            },
            {
              lbl: isEn ? 'Undetermined Intent Y10–Y34' : 'Intenção Indeterminada Y10–Y34',
              valTxt: `${uiY} AIHs`,
              pct: Math.min(100, Math.max(6, Math.round((uiY / 20) * 100))),
              cls: 'bar-violet'
            },
            {
              lbl: isEn ? 'Clinical-Age Plausibility Alerts' : 'Alertas de Plausibilidade Clínico-Etária',
              valTxt: `${flaggedN} (${anomN} HIGH · ${revN} REV)`,
              pct: Math.min(100, Math.max(6, Math.round((flaggedN / 20) * 100))),
              cls: 'bar-amber'
            }
          ];
          return `
            <div class="q-card">
              <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
                <div>
                  <h3>${isEn ? '6. Secondary Surveillance, DIAGSEC Completeness & Plausibility' : '6. Vigilância Secundária, Completude DIAGSEC & Plausibilidade'}</h3>
                  <p class="muted">${isEn ? 'Hospital coding limits (DIAGSEC2..9 = 0%) plus separate Y10–Y34, T36–T50, and clinical-age anomaly flags without deleting raw records.' : 'Limites de preenchimento (DIAGSEC2..9 = 0%) somados às camadas separadas Y10–Y34, T36–T50 e alertas etários sem remoção silenciosa.'}</p>
                </div>
                <button type="button" class="btn-primary" data-ws-route="research/epidemiology">${isEn ? 'Open Research Filter & Evidence →' : 'Abrir Filtro & Auditoria →'}</button>
              </div>
              ${chartMetaBarHtml(esc, isEn, {
                population: 'Accepted 0–17 AIHs',
                period: `${m.annualYear} (12m)`,
                unit: 'Unique AIHs / Completeness %',
                denominator: `n=${m.annualAccepted.toLocaleString()}`
              })}
              <div style="display:flex; flex-direction:column; gap:8px;">
                ${bars.map(b => `
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:2px;">
                      <span>${esc(b.lbl)}</span>
                      <strong class="mono">${esc(b.valTxt)}</strong>
                    </div>
                    <div class="bar-bg sm"><div class="hbar-fill ${b.cls}" style="width:${b.pct}%;"></div></div>
                  </div>
                `).join('')}
              </div>
            </div>
          `;
        })()}
      </div>
    `;
  }

  function renderCoverSection(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    const originText = cfg.projectOriginConception
      ? esc(cfg.projectOriginConception)
      : (isEn ? `Pending confirmation · Earliest Git commit: ${cfg.firstGitCommitDate}` : `Concepção pendente · Primeiro commit Git: ${cfg.firstGitCommitDate}`);

    return `
      <section class="ws-cover-hero">
        <div class="badges" style="margin-bottom:10px;">
          <span class="badge badge-cyan mono">${esc(cfg.releaseVersion || 'v3.1.0')}</span>
          <span class="badge badge-indigo">DATASUS · SIH/SUS</span>
          <span class="badge badge-teal">Montes Claros/MG · 0–17</span>
          <span class="badge badge-muted">${esc(isEn ? cfg.ownershipEn : cfg.ownershipPt)}</span>
        </div>
        <h1 class="ws-cover-title">${esc(cfg.officialTitle)}</h1>
        <p class="ws-cover-sub">${esc(isEn ? cfg.subtitleEn : cfg.subtitlePt)}</p>
        <p style="margin:10px 0 0; color:var(--muted); max-width:78ch; line-height:1.6;">
          ${isEn
            ? 'An open, reproducible healthcare data engineering and epidemiological research platform transforming Brazilian public hospitalization microdata (RD*.dbc) into audited, stage-reconciled evidence while upholding strict scientific safeguards.'
            : 'Plataforma aberta e reproduzível de engenharia de dados e análise epidemiológica que transforma microdados públicos hospitalares do SUS (RD*.dbc) em evidências auditadas, reconciliadas etapa por etapa e com rigor científico.'}
        </p>

        <div class="ws-kpi-grid" style="margin-top:18px;">
          <div class="kpi-tile accent-cyan">
            <p class="kpi-lbl">${isEn ? 'Jan 2024 Initial Pilot' : 'Piloto Inicial (Jan/24)'}</p>
            <p class="kpi-num mono">${m.pilotJanAccepted.toLocaleString()}</p>
            <p class="muted">${isEn ? `Accepted 0–17 AIHs (${m.pilotJanCapV} Cap. V)` : `AIHs 0–17 aceitas (${m.pilotJanCapV} Cap. V)`}</p>
          </div>
          <div class="kpi-tile accent-indigo">
            <p class="kpi-lbl">${isEn ? '2024 Annual Cohort' : 'Coorte Anual 2024'}</p>
            <p class="kpi-num mono">${m.annualAccepted.toLocaleString()}</p>
            <p class="muted">${isEn ? `Validated AIHs · ${m.annualCapV} Cap. V primary` : `AIHs validadas · ${m.annualCapV} Cap. V`}</p>
          </div>
          <div class="kpi-tile accent-emerald">
            <p class="kpi-lbl">${isEn ? 'Automated QA Suite' : 'Suíte Automatizada'}</p>
            <p class="kpi-num mono">${cfg.automatedTestCount || 51}</p>
            <p class="muted">${isEn ? 'Pytest checks + SHA-256 manifest' : 'Testes Pytest + manifesto SHA-256'}</p>
          </div>
          <div class="kpi-tile accent-amber">
            <p class="kpi-lbl">${isEn ? '2015–2025 Series' : 'Série 2015–2025'}</p>
            <p class="kpi-num mono">${m.covValidated}/${m.covTotal}</p>
            <p class="muted">${isEn ? `${m.covPending} pending · Mode 3 locked` : `${m.covPending} pendentes · Modo 3 travado`}</p>
          </div>
        </div>

        <div class="ws-status-grid" style="margin-top:14px;">
          <div class="kpi-tile accent-teal" style="padding:10px 12px;">
            <p class="kpi-lbl">${isEn ? 'Engineering' : 'Engenharia'}</p>
            <span class="badge badge-cyan" style="align-self:flex-start;">${isEn ? 'In Development' : 'Em Desenvolvimento'}</span>
          </div>
          <div class="kpi-tile accent-emerald" style="padding:10px 12px;">
            <p class="kpi-lbl">${isEn ? 'Annual Cohort 2024' : 'Coorte Anual 2024'}</p>
            <span class="badge badge-success" style="align-self:flex-start;">${isEn ? 'Validated (12/12)' : 'Validada (12/12)'}</span>
          </div>
          <div class="kpi-tile accent-amber" style="padding:10px 12px;">
            <p class="kpi-lbl">${isEn ? 'Historical Expansion' : 'Expansão Histórica'}</p>
            <span class="badge badge-warning" style="align-self:flex-start;">${isEn ? 'Pending (120/132)' : 'Pendente (120/132)'}</span>
          </div>
          <div class="kpi-tile accent-violet" style="padding:10px 12px;">
            <p class="kpi-lbl">${isEn ? 'Scientific Publication' : 'Publicação Científica'}</p>
            <span class="badge badge-violet" style="align-self:flex-start;">${isEn ? 'In Preparation' : 'Em Preparação'}</span>
          </div>
        </div>
      </section>

      <section class="ws-portal-grid" style="margin-top:16px;">
        <div class="ws-portal-card exec">
          <div>
            <div class="badges" style="margin-bottom:8px;">
              <span class="badge badge-cyan">01 · EXECUTIVE ANALYSIS</span>
              <span class="badge badge-muted">${isEn ? 'Managers & Public' : 'Gestores & Público'}</span>
            </div>
            <h2 style="font-size:18px; margin-bottom:6px;">${isEn ? 'Executive Analysis & Research Results' : 'Análise Executiva & Resultados'}</h2>
            <p class="muted">${isEn ? 'Explore problem relevance, DATASUS origin, interactive 6-stage pipeline, vibrant 2024 visualizations, limitations, and honest roadmap without code jargon.' : 'Explore a relevância, origem no DATASUS, pipeline visual, gráficos coloridos de 2024, limitações metodológicas e próximos passos.'}</p>
          </div>
          <button type="button" class="btn-primary" style="min-height:42px; justify-content:center;" data-ws-route="overview/executive-summary">
            ${isEn ? 'Enter Executive Analysis →' : 'Abrir Análise Executiva →'}
          </button>
        </div>

        <div class="ws-portal-card tech">
          <div>
            <div class="badges" style="margin-bottom:8px;">
              <span class="badge badge-indigo">02 · TECHNICAL ANALYSIS</span>
              <span class="badge badge-muted">${isEn ? 'Engineers & Researchers' : 'Engenheiros & Pesquisadores'}</span>
            </div>
            <h2 style="font-size:18px; margin-bottom:6px;">${isEn ? 'Technical Engineering & Audit Workbench' : 'Workbench Técnico & Auditoria'}</h2>
            <p class="muted">${isEn ? 'Inspect the Extraction Harness sandbox, stage reconciliation funnel, 10+3 dictionary, SQL models, README, weekly notebooks, checklists, and JSONL logs.' : 'Inspecione o Extraction Harness, funil de reconciliação, dicionário 10+3, SQL, README, registros semanais e logs reais JSONL.'}</p>
          </div>
          <button type="button" style="min-height:42px; justify-content:center; border-color:var(--viz-indigo); color:var(--text);" data-ws-route="engineering/architecture">
            ${isEn ? 'Enter Technical Analysis →' : 'Abrir Análise Técnica →'}
          </button>
        </div>
      </section>

      <section class="q-card" style="margin-top:16px;">
        <p class="q-eyebrow">${isEn ? 'Project Creator & Scope Snapshot' : 'Autoria & Escopo do Projeto'}</p>
        <div class="grid-3">
          <div class="subcard">
            <p class="kpi-lbl">${isEn ? 'Creator & Positioning' : 'Criador & Posicionamento'}</p>
            <p style="margin:0; font-weight:700;">${esc(cfg.creatorName)} <span class="muted mono">(@${esc(cfg.creatorHandle)})</span></p>
            <p class="muted">${esc(isEn ? cfg.backgroundEn : cfg.backgroundPt)} · ${esc(isEn ? cfg.academicStatusEn : cfg.academicStatusPt)} (${esc(isEn ? cfg.educationEn : cfg.educationPt)})</p>
          </div>
          <div class="subcard">
            <p class="kpi-lbl">${isEn ? 'Target Territory & Stack' : 'Território & Stack'}</p>
            <p style="margin:0; font-weight:700;">Montes Claros/MG · <span class="mono">MUNIC_RES 314330</span></p>
            <p class="muted">Python 3.12 · Pandas · PyArrow · SQL · Pytest (${cfg.automatedTestCount || 51}) · Streamlit · Power BI (Planned)</p>
          </div>
          <div class="subcard">
            <p class="kpi-lbl">${isEn ? 'Project Origin & Governance' : 'Origem & Governança'}</p>
            <p style="margin:0; font-weight:700;">Apache-2.0 · SHA-256 Manifest</p>
            <p class="muted">${originText}</p>
          </div>
        </div>
      </section>
    `;
  }

  function renderCustomDestination(ctx, routeId, mountEl) {
    const { isEn, escapeHtml: esc, snap } = ctx;
    const m = global.getSharedVerifiedMetrics(snap);
    const key = ((global.WS_ROUTE_INDEX[routeId] || {}).renderer || {}).key;

    if (routeId === 'cover') {
      mountEl.innerHTML = renderCoverSection(ctx, m);
      return;
    }

    if (key === 'executive-summary' || key === 'objectives' || key === 'context' || key === 'research-scope') {
      mountEl.innerHTML = `
        <div class="q-card glow">
          <p class="q-eyebrow">${isEn ? 'Research & Institutional Overview' : 'Visão Geral & Pesquisa'}</p>
          <h2 style="font-size:19px; margin-bottom:10px;">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].en : global.WS_ROUTE_INDEX[routeId].pt)}</h2>
          <p style="line-height:1.65; margin:0 0 14px;">
            ${isEn
              ? 'This infrastructure converts raw compressed Brazilian public hospital records (DATASUS SIH/SUS RD*.dbc) into organized, reconciled, and verifiable datasets focused on pediatric and adolescent mental health (ages 0–17) in Montes Claros, MG (2015–2025 scope).'
              : 'Esta infraestrutura converte registros hospitalares públicos comprimidos do DATASUS (SIH/SUS RD*.dbc) em bases organizadas, reconciliadas e verificáveis sobre saúde mental infantojuvenil (0–17 anos) em Montes Claros, MG (escopo 2015–2025).'}
          </p>
          <div class="grid-3">
            <div class="kpi-tile accent-cyan"><p class="kpi-lbl">MUNIC_RES</p><p class="kpi-num mono">314330</p><p class="muted">Montes Claros, MG</p></div>
            <div class="kpi-tile accent-violet"><p class="kpi-lbl">${isEn ? 'Pediatric Scope' : 'População-Alvo'}</p><p class="kpi-num">0–17</p><p class="muted">${isEn ? '5 normalized age strata (COD_IDADE)' : '5 faixas normalizadas (COD_IDADE)'}</p></div>
            <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Care Setting' : 'Ambiente'}</p><p class="kpi-num">${isEn ? 'Inpatient' : 'Hospitalar'}</p><p class="muted">${isEn ? 'Hospital AIHs only ≠ community prevalence' : 'Apenas AIHs ≠ prevalência populacional'}</p></div>
          </div>
          <div class="btn-row" style="margin-top:14px;">
            <button type="button" class="btn-primary" data-ws-route="research/charts">${isEn ? 'Explore 2024 Charts & Indicators →' : 'Explorar Gráficos & Indicadores →'}</button>
            <button type="button" data-ws-route="docs/readme">${isEn ? 'Read Complete README' : 'Ler README Completo'}</button>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'project-status' || key === 'validation-reports' || key === 'acquisition-modes') {
      const cov = snap.coverage_summary || {};
      const valComps = cov.validated_competencies || [];
      mountEl.innerHTML = `
        <div class="q-card glow">
          <div class="sec-head">
            <div>
              <h2>${isEn ? 'Verified Project Status, Modes (1–3) & 2015–2025 Coverage' : 'Status Real, Modos (1–3) & Cobertura 2015–2025'}</h2>
              <p class="muted">${isEn ? 'Clear separation between validated, pending, and intentionally locked modules.' : 'Separação transparente entre módulos validados, pendentes e bloqueados.'}</p>
            </div>
            <span class="badge ${m.mode3Locked ? 'badge-danger' : 'badge-success'} mono">MODE 3: ${m.mode3Locked ? 'LOCKED' : 'UNLOCKED'}</span>
          </div>
          <div class="ws-kpi-grid" style="margin-bottom:14px;">
            <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Validated Months' : 'Meses Validados'}</p><p class="kpi-num mono">${m.covValidated}/${m.covTotal}</p><p class="muted">${esc(valComps.join(', '))}</p></div>
            <div class="kpi-tile accent-amber"><p class="kpi-lbl">${isEn ? 'Pending Series' : 'Série Pendente'}</p><p class="kpi-num mono">${m.covPending}</p><p class="muted">2015–2023 &amp; 2025</p></div>
            <div class="kpi-tile accent-cyan"><p class="kpi-lbl">Mode 1 · Manual</p><p class="kpi-num">${isEn ? 'Active' : 'Ativo'}</p><p class="muted">${isEn ? 'Local .dbc + SHA-256 guard' : '.dbc local + trava SHA-256'}</p></div>
            <div class="kpi-tile accent-indigo"><p class="kpi-lbl">Mode 2 · Pilot/Year</p><p class="kpi-num">${isEn ? 'Controlled' : 'Controlado'}</p><p class="muted">${m.annualYear} (12/12 validated)</p></div>
          </div>
          <div class="btn-row">
            <button type="button" class="btn-primary" data-ws-route="audit/harness-demo">${isEn ? 'Open Extraction Harness Sandbox →' : 'Abrir Sandbox do Harness →'}</button>
            <button type="button" data-ws-route="research/limitations">${isEn ? 'Review Methodological Limitations' : 'Ver Limitações Metodológicas'}</button>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'icd10-classification' || key === 'annual-cohort' || key === 'charts-indicators' || key === 'age-distribution') {
      mountEl.innerHTML = renderChartsGalleryHtml(ctx, m);
      return;
    }

    if (key === 'geography-analysis') {
      mountEl.innerHTML = `
        <div class="q-card glow">
          <h2>${isEn ? 'Geographic Delimitation: MUNIC_RES vs. MUNIC_MOV' : 'Análise Geográfica: MUNIC_RES vs. MUNIC_MOV'}</h2>
          <p class="muted" style="margin:6px 0 14px;">${isEn ? 'Primary inclusion requires residence in Montes Claros (IBGE 314330). Hospitalization municipality (MUNIC_MOV) is preserved as supplementary context.' : 'A inclusão primária exige residência em Montes Claros (IBGE 314330). O município do hospital (MUNIC_MOV) permanece como contexto complementar.'}</p>
          <div class="ws-kpi-grid">
            <div class="kpi-tile accent-indigo"><p class="kpi-lbl">Raw MG (2024 12m)</p><p class="kpi-num mono">${m.annualRaw.toLocaleString()}</p><p class="muted">100% MG RD files</p></div>
            <div class="kpi-tile accent-rose"><p class="kpi-lbl">${isEn ? 'Excluded Stage 1' : 'Excluídas Etapa 1'}</p><p class="kpi-num mono">${Number(m.reconciliationAnnual.rejected_stage_1_geography || 1523625).toLocaleString()}</p><p class="muted">MUNIC_RES != 314330</p></div>
            <div class="kpi-tile accent-cyan"><p class="kpi-lbl">MOC Residents (All Ages)</p><p class="kpi-num mono">${m.annualMoc.toLocaleString()}</p><p class="muted">MUNIC_RES = "314330"</p></div>
            <div class="kpi-tile accent-emerald"><p class="kpi-lbl">MOC Pediatric (0–17)</p><p class="kpi-num mono">${m.annualAccepted.toLocaleString()}</p><p class="muted">${((m.annualAccepted / Math.max(1, m.annualMoc)) * 100).toFixed(1)}% of MOC AIHs</p></div>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'data-limitations') {
      const items = [
        [isEn ? 'AIH ≠ Unique Patient' : 'AIH ≠ Paciente Único', isEn ? `${m.annualAccepted.toLocaleString()} AIHs are hospital billing authorizations; a single prolonged stay may produce continuation AIHs.` : `${m.annualAccepted.toLocaleString()} AIHs são autorizações de faturamento hospitalar; internações longas podem gerar AIHs de continuação.`],
        [isEn ? 'Readmission Constraints' : 'Limites para Reinternação', isEn ? 'Public RD microdata lack a persistent patient key across visits, so individual readmission rates are not calculated.' : 'Microdados públicos (RD) não possuem chave longitudinal de paciente; portanto taxas de reinternação não são calculadas.'],
        [isEn ? 'Inpatient Setting Only' : 'Apenas Rede Hospitalar SUS', isEn ? 'Outpatient clinics, CAPS, ER visits without admission, and private care are outside SIH/SUS.' : 'CAPS, ambulatórios, pronto-socorro sem internação e saúde suplementar não integram o SIH/SUS.'],
        [isEn ? 'X60–X84 ≠ Suicide Attempts' : 'X60–X84 ≠ Tentativa de Suicídio', isEn ? 'External-cause codes are kept separate and never inferred as confirmed suicide attempts.' : 'Códigos de causa externa ficam separados e jamais são inferidos como tentativa de suicídio.']
      ];
      mountEl.innerHTML = `
        <div class="q-card glow">
          <p class="q-eyebrow">${isEn ? 'Methodological Safeguards' : 'Salvaguardas Metodológicas'}</p>
          <h2 style="margin-bottom:12px;">${isEn ? 'Data Limitations & Scientific Responsibility' : 'Limitações dos Dados & Responsabilidade Científica'}</h2>
          <div class="grid-2">
            ${items.map(([t, b]) => `<div class="kpi-tile accent-amber"><h3 style="margin-bottom:4px; color:var(--viz-amber);">${esc(t)}</h3><p class="muted" style="color:var(--text);">${esc(b)}</p></div>`).join('')}
          </div>
        </div>
      `;
      return;
    }

    if (key === 'system-architecture') {
      const nodes = [
        ['01', 'DATASUS FTP', isEn ? 'RD*.dbc state microdata' : 'Arquivos RD*.dbc por UF'],
        ['02', 'Extraction Harness', isEn ? 'SHA-256 + Mode 1–3 gates' : 'SHA-256 + Travas Modos 1–3'],
        ['03', 'Python ETL (src/)', isEn ? 'pyreaddbc + COD_IDADE + MOC' : 'pyreaddbc + COD_IDADE + MOC'],
        ['04', 'Data Validation', isEn ? 'Dates + Reconciliation Funnel' : 'Datas + Funil de Reconciliação'],
        ['05', 'SQL Modeling (sql/)', isEn ? 'Schema + AIH-unit Queries' : 'Schema + Queries por AIH'],
        ['06', 'Quantum UI / BI', isEn ? 'Web Platform & Planned .pbix' : 'Plataforma Web & BI Futuro']
      ];
      const sel = nodes[activePipelineIdx] || nodes[0];
      mountEl.innerHTML = `
        <div class="q-card glow">
          <h2>${isEn ? 'Interactive 6-Stage System Architecture' : 'Arquitetura Interativa em 6 Camadas'}</h2>
          <p class="muted">${isEn ? 'Click any stage to inspect its engineering role and preservation guarantee.' : 'Clique em qualquer etapa para inspecionar seu papel e garantia de rastreabilidade.'}</p>
          <div class="pipeline-flow">
            ${nodes.map((n, idx) => `
              <button type="button" class="pipeline-node ${idx === activePipelineIdx ? 'active' : ''}" data-ws-pipe="${idx}">
                <span class="pipeline-step-num">${n[0]}</span>
                <strong style="font-size:12px;">${esc(n[1])}</strong>
                <span class="muted" style="font-size:11px;">${esc(n[2])}</span>
              </button>
            `).join('')}
          </div>
          <div class="kpi-tile accent-cyan">
            <h3 style="margin-bottom:4px;">${sel[0]} · ${esc(sel[1])}</h3>
            <p class="muted" style="color:var(--text);">${esc(sel[2])}</p>
          </div>
          <div class="btn-row" style="margin-top:12px;">
            <button type="button" class="btn-primary" data-ws-route="overview/stack">${isEn ? 'Open Technical Workbench Overview' : 'Abrir Painel Geral de Engenharia'}</button>
            <button type="button" data-ws-route="engineering/etl">${isEn ? 'Inspect Stage 0–4 ETL Funnel' : 'Inspecionar Funil ETL Etapas 0–4'}</button>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'harness-overview' || key === 'etl-pipeline' || key === 'error-reports' || key === 'processing-snapshots' || key === 'execution-logs') {
      const rec = m.reconciliationAnnual || {};
      const lines = [
        { cls: 'term-info', txt: `[1/6] DATASUS FTP verified: ${m.annualUf} ${m.annualYear}-01..${m.annualYear}-12 (${m.monthsValidated}/12 validated)` },
        { cls: 'term-ok', txt: `[2/6] SHA-256 & decompression verified across 12 DBCs · latest: ${m.latestSha256.slice(0, 16)}...` },
        { cls: 'term-info', txt: `[3/6] Stage 1 Geography (MUNIC_RES=314330): ${m.annualRaw.toLocaleString()} -> ${m.annualMoc.toLocaleString()} MOC` },
        { cls: 'term-ok', txt: `[4/6] Stage 2 Pediatric Age (0–17 COD_IDADE): ${m.annualMoc.toLocaleString()} -> ${m.annualAccepted.toLocaleString()} accepted` },
        { cls: 'term-ok', txt: `[5/6] Stage 3–4 Dates & Quality: 0 invalid dates · ${m.annualCapV} Cap. V · reconciliation_balanced=${Boolean(rec.reconciliation_balanced)}` },
        { cls: 'term-lock', txt: `[6/6] Static GitHub Pages never executes Python · Mode 3 (2015–2025) stays LOCKED` }
      ].slice(0, guidedHarnessStep);

      const funnel = [
        { lbl: isEn ? 'Stage 0 · Raw MG Input' : 'Etapa 0 · Bruto MG', val: m.annualRaw, pct: 100, cls: 'bar-indigo' },
        { lbl: isEn ? 'Stage 1 · MOC Residence (314330)' : 'Etapa 1 · Residentes MOC', val: m.annualMoc, pct: Math.max(4, Math.round((m.annualMoc / Math.max(1, m.annualRaw)) * 100)), cls: 'bar-cyan' },
        { lbl: isEn ? 'Stage 2 · Ages 0–17 Accepted' : 'Etapa 2 · Faixa 0–17 Aceita', val: m.annualAccepted, pct: Math.max(3, Math.round((m.annualAccepted / Math.max(1, m.annualRaw)) * 100)), cls: 'bar-emerald' },
        { lbl: isEn ? 'Stage 3–4 · Principal Cap. V' : 'Etapa 3–4 · Cap. V Principal', val: m.annualCapV, pct: 2, cls: 'bar-violet' }
      ];

      mountEl.innerHTML = `
        <div class="q-card glow" style="margin-bottom:14px;">
          <div class="sec-head">
            <div>
              <h2>${esc(isEn ? global.WS_ROUTE_INDEX[routeId].en : global.WS_ROUTE_INDEX[routeId].pt)}</h2>
              <p class="muted">${isEn ? 'Reproduced directly from verified Python Execution Harness outputs (2024 cohort & latest execution snapshot).' : 'Reproduzido diretamente das saídas verificadas do Extraction Harness Python.'}</p>
            </div>
            <span class="badge ${ctx.snap.validation_status === 'PASSED' ? 'badge-success' : 'badge-warning'} mono">${esc(ctx.snap.validation_status)} · ${esc(m.latestExecutionId)}</span>
          </div>
          <div style="display:flex; flex-direction:column; gap:8px; margin-bottom:14px;">
            ${funnel.map(f => `
              <div>
                <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:2px;">
                  <strong>${esc(f.lbl)}</strong>
                  <span class="mono">${f.val.toLocaleString()} AIHs</span>
                </div>
                <div class="bar-bg"><div class="hbar-fill ${f.cls}" style="width:${f.pct}%;"></div></div>
              </div>
            `).join('')}
          </div>
          <div class="btn-row" style="margin-bottom:8px;">
            <button type="button" id="wsGuidedStepBtn" class="btn-primary">${isEn ? 'Step Walkthrough' : 'Avançar Passo'}</button>
            <button type="button" id="wsGuidedResetBtn">${isEn ? 'Reset' : 'Reiniciar'}</button>
            <button type="button" data-ws-route="audit/harness-demo">${isEn ? 'Open Full Harness & Log Importer →' : 'Abrir Harness Completo & Logs →'}</button>
          </div>
          <div class="terminal-box">
            ${lines.map(l => `<div class="term-line ${l.cls}">${esc(l.txt)}</div>`).join('')}
          </div>
        </div>
      `;
      return;
    }

    // Remaining engineering / audit / docs focused cards
    mountEl.innerHTML = `
      <div class="q-card glow">
        <p class="q-eyebrow">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].catEn : global.WS_ROUTE_INDEX[routeId].catPt)}</p>
        <h2 style="margin-bottom:8px;">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].en : global.WS_ROUTE_INDEX[routeId].pt)}</h2>
        <p class="muted" style="color:var(--text); margin-bottom:14px;">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].descEn : global.WS_ROUTE_INDEX[routeId].descPt)}</p>
        <div class="ws-kpi-grid" style="margin-bottom:14px;">
          <div class="kpi-tile accent-cyan"><p class="kpi-lbl">SHA-256</p><p class="kpi-num">72+</p><p class="muted">${isEn ? 'Tracked artifacts in manifest' : 'Artefatos no manifesto'}</p></div>
          <div class="kpi-tile accent-emerald"><p class="kpi-lbl">Pytest QA</p><p class="kpi-num mono">${(global.PROJECT_PROFILE_CONFIG || {}).automatedTestCount || 51}</p><p class="muted">${isEn ? 'Passing automated checks' : 'Checagens automatizadas'}</p></div>
          <div class="kpi-tile accent-indigo"><p class="kpi-lbl">SQL Layer</p><p class="kpi-num" style="font-size:16px;">${isEn ? 'Implemented' : 'Implementado'}</p><p class="muted">sql/schema.sql (not live DB)</p></div>
          <div class="kpi-tile accent-rose"><p class="kpi-lbl">Mode 3 Gate</p><p class="kpi-num" style="font-size:16px;">LOCKED</p><p class="muted">YAML + CLI protected</p></div>
        </div>
        <div class="btn-row">
          <button type="button" class="btn-primary" data-ws-route="docs/readme">${isEn ? 'Complete README' : 'README Completo'}</button>
          <button type="button" data-ws-route="engineering/cleaning">${isEn ? '10+3 Field Dictionary' : 'Dicionário 10+3 Campos'}</button>
          <button type="button" data-ws-route="audit/harness-demo">${isEn ? 'Harness Sandbox & Logs' : 'Harness & Logs'}</button>
          <button type="button" data-ws-route="docs/weeks/w1">${isEn ? 'Weekly Records (W1–W4)' : 'Registros Semanais'}</button>
        </div>
      </div>
    `;
  }

  function enhanceReadmeCollapsible(ctx) {
    const readmeBox = document.getElementById('readmeContainer');
    const article = readmeBox && readmeBox.querySelector('.readme-document');
    if (!article || article.dataset.wsCollapsible === '1') return;

    const { isEn } = ctx;
    const nodes = Array.from(article.children);
    const introNodes = [];
    const groups = [];
    let currentGroup = null;

    nodes.forEach(node => {
      if (node.tagName === 'H2') {
        currentGroup = { title: node.innerHTML, items: [] };
        groups.push(currentGroup);
      } else if (currentGroup) {
        currentGroup.items.push(node);
      } else {
        introNodes.push(node);
      }
    });

    if (groups.length < 2) return;
    article.dataset.wsCollapsible = '1';

    const toolbar = document.createElement('div');
    toolbar.className = 'readme-toolbar';
    toolbar.innerHTML = `
      <span class="muted"><strong>${groups.length}</strong> ${isEn ? 'collapsible technical chapters' : 'capítulos técnicos colapsáveis'}</span>
      <div class="btn-row">
        <button type="button" id="wsReadmeExpandAll">${isEn ? 'Expand All' : 'Expandir Tudo'}</button>
        <button type="button" id="wsReadmeCollapseAll">${isEn ? 'Collapse All' : 'Recolher Tudo'}</button>
      </div>
    `;

    article.innerHTML = '';
    introNodes.forEach(n => article.appendChild(n));
    article.appendChild(toolbar);

    groups.forEach((g, idx) => {
      const det = document.createElement('details');
      det.className = 'readme-section-details';
      if (idx < 3) det.open = true;
      const sum = document.createElement('summary');
      sum.innerHTML = g.title;
      det.appendChild(sum);
      const body = document.createElement('div');
      body.style.marginTop = '10px';
      g.items.forEach(el => body.appendChild(el));
      det.appendChild(body);
      article.appendChild(det);
    });

    const expBtn = document.getElementById('wsReadmeExpandAll');
    const colBtn = document.getElementById('wsReadmeCollapseAll');
    if (expBtn) expBtn.addEventListener('click', () => article.querySelectorAll('details.readme-section-details').forEach(d => { d.open = true; }));
    if (colBtn) colBtn.addEventListener('click', () => article.querySelectorAll('details.readme-section-details').forEach(d => { d.open = false; }));
  }

  function renderSearchModalHtml(ctx) {
    if (!searchOpen || !global.WS_SEARCH) return '';
    const { isEn, escapeHtml: esc } = ctx;
    const res = global.WS_SEARCH.searchProject(ctx, searchQuery);
    let flatIdx = -1;

    return `
      <div class="ws-search-backdrop" id="wsSearchBackdrop" role="dialog" aria-modal="true" aria-label="${isEn ? 'Global Project Search' : 'Busca Global do Projeto'}">
        <div class="ws-search-modal">
          <div class="ws-search-head">
            <span>🔍</span>
            <input id="wsSearchInput" type="text" value="${esc(searchQuery)}" placeholder="${isEn ? 'Search destinations, README, weeks, fields, CID-10, metrics...' : 'Buscar destinos, README, semanas, campos, CID-10, métricas...'}" autocomplete="off" />
            <button type="button" id="wsSearchCloseBtn">Esc</button>
          </div>
          <div class="ws-search-results">
            ${res.total === 0
              ? `<p class="muted" style="padding:18px; text-align:center;">${isEn ? `No matches found for "${esc(searchQuery)}". Try COD_IDADE, F329, Mode 3, Week 2, or SHA-256.` : `Nenhum resultado para "${esc(searchQuery)}". Tente COD_IDADE, F329, Modo 3, Semana 2 ou SHA-256.`}</p>`
              : res.groups.map(g => `
                <div>
                  <p class="q-eyebrow" style="margin:4px 0 6px;">${esc(g.catLabel)}</p>
                  <div style="display:flex; flex-direction:column; gap:6px;">
                    ${g.items.map(hit => {
                      flatIdx += 1;
                      const isFocused = flatIdx === searchFocusIdx;
                      return `
                        <button type="button" class="ws-search-hit ${isFocused ? 'focused' : ''}" data-search-route="${esc(hit.routeId)}" data-search-idx="${flatIdx}">
                          <strong>${global.WS_SEARCH.highlightEscaped(hit.title, res.query, esc)}</strong>
                          <span class="muted" style="font-size:12px;">${global.WS_SEARCH.highlightEscaped(hit.excerpt, res.query, esc)}</span>
                        </button>
                      `;
                    }).join('')}
                  </div>
                </div>
              `).join('')}
          </div>
        </div>
      </div>
    `;
  }

  function renderWorkspaceShell() {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    const { isEn, escapeHtml: esc, state } = ctx;
    const nav = getNavState(state);
    nav.activeRoute = global.WS_NAV_HELPERS.resolveRoute(nav.activeRoute, 'cover');
    ensureParentExpanded(nav, nav.activeRoute);

    const appEl = document.getElementById('wsAppShell');
    if (appEl) appEl.classList.toggle('sidebar-collapsed', Boolean(nav.sidebarCollapsed));

    // 1. Topbar
    const topbarEl = document.getElementById('wsTopbar');
    if (topbarEl) {
      const cfg = global.PROJECT_PROFILE_CONFIG || {};
      const safeTs = state.lastSavedAt ? String(state.lastSavedAt).replace(/[^0-9:]/g, '').slice(0, 8) : '';
      topbarEl.innerHTML = `
        <div class="ws-topbar-inner">
          <div class="ws-brand-group">
            <button type="button" id="wsMobileMenuBtn" class="ws-mobile-menu-btn" aria-label="${isEn ? 'Open directory' : 'Abrir diretório'}">☰</button>
            <button type="button" id="wsSidebarToggleBtn" aria-label="${isEn ? 'Toggle sidebar' : 'Alternar barra lateral'}" title="${isEn ? 'Toggle sidebar' : 'Recolher/expandir menu'}">${nav.sidebarCollapsed ? '☰' : '◧'}</button>
            <button type="button" class="ws-brand-btn" data-ws-route="cover">
              <span style="color:var(--viz-cyan);">◆</span> ${esc(cfg.officialTitle)} <span class="badge badge-cyan mono" style="margin-left:4px;">${esc(cfg.releaseVersion)}</span>
            </button>
          </div>
          <div class="ws-top-actions">
            <button type="button" id="wsSearchTriggerBtn" class="ws-search-trigger">
              <span>🔍 <span class="ws-search-label">${isEn ? 'Search project...' : 'Buscar no projeto...'}</span></span>
              <span class="ws-kbd">Ctrl K</span>
            </button>
            <div class="ws-lens-switch" role="group" aria-label="Lens">
              <button type="button" id="wsLensExecBtn" class="${nav.lens === 'executive' ? 'active' : ''}">${isEn ? 'Executive' : 'Executivo'}</button>
              <button type="button" id="wsLensTechBtn" class="${nav.lens === 'technical' ? 'active' : ''}">${isEn ? 'Technical' : 'Técnico'}</button>
            </div>
            <div class="lang-switch" role="group" aria-label="Language">
              <button type="button" id="wsLangEnBtn" class="${state.lang === 'en' ? 'active' : ''}">EN</button>
              <button type="button" id="wsLangPtBtn" class="${state.lang === 'pt' ? 'active' : ''}">PT</button>
            </div>
            <button type="button" id="wsThemeBtn" aria-label="${isEn ? 'Switch theme' : 'Alternar tema'}">${state.theme === 'dark' ? '☀️' : '🌙'}</button>
            <span class="badge badge-success mono" title="${isEn ? 'Saved locally in browser' : 'Salvo localmente'}">${safeTs ? `● ${safeTs}` : '●'}</span>
            <div class="ws-tools-anchor">
              <button type="button" id="wsToolsBtn" aria-expanded="${toolsOpen ? 'true' : 'false'}">⚙ ${isEn ? 'Tools' : 'Ferramentas'} ▾</button>
              <div id="wsToolsMenu" class="ws-tools-menu ${toolsOpen ? '' : 'hidden'}">
                <button type="button" class="ws-tools-item" data-ws-proxy="printPdfBtn">🖨️ ${isEn ? 'Print / Export PDF (A4)' : 'Imprimir / Exportar PDF (A4)'}</button>
                <button type="button" class="ws-tools-item" data-ws-proxy="exportJsonBtn">⬇ ${isEn ? 'Export Backup JSON' : 'Exportar Backup JSON'}</button>
                <button type="button" class="ws-tools-item" data-ws-proxy="importJsonBtn">⬆ ${isEn ? 'Import Backup JSON' : 'Importar Backup JSON'}</button>
                <button type="button" class="ws-tools-item" data-ws-proxy="copyLockBtn">${document.getElementById('copyLockBtn')?.textContent || (isEn ? '🔒 Copy Lock PIN' : '🔒 Bloqueio PIN')}</button>
                <div class="ws-tools-sep"></div>
                <button type="button" class="ws-tools-item" style="color:var(--viz-rose);" data-ws-proxy="resetBtn">↺ ${isEn ? 'Restore Defaults (Click 2×)' : 'Restaurar Padrão (2× cliques)'}</button>
              </div>
            </div>
          </div>
        </div>
      `;
    }

    // 2. Desktop Sidebar & Mobile Drawer
    const treeHtml = renderTreeHtml(ctx, nav);
    const sidebarEl = document.getElementById('wsSidebar');
    if (sidebarEl) sidebarEl.innerHTML = treeHtml;

    const drawerWrap = document.getElementById('wsMobileDrawerWrap');
    if (drawerWrap) {
      drawerWrap.innerHTML = drawerOpen ? `
        <div class="ws-drawer-backdrop" id="wsDrawerBackdrop"></div>
        <aside class="ws-drawer" aria-label="${isEn ? 'Mobile navigation directory' : 'Diretório móvel'}">
          <div style="display:flex; justify-content:space-between; align-items:center; padding-bottom:8px; border-bottom:1px solid var(--border);">
            <strong style="color:var(--viz-cyan);">${isEn ? 'Project Directory' : 'Diretório do Projeto'}</strong>
            <button type="button" id="wsDrawerCloseBtn">✕</button>
          </div>
          ${treeHtml}
        </aside>
      ` : '';
    }

    // 3. Breadcrumbs & Page Header & Main Workspace Switching
    const crumbs = global.WS_NAV_HELPERS.getBreadcrumbs(nav.activeRoute, isEn);
    const bcEl = document.getElementById('wsBreadcrumbs');
    if (bcEl) {
      bcEl.classList.toggle('hidden', nav.activeRoute === 'cover');
      bcEl.innerHTML = crumbs.map((c, i) => `
        ${i > 0 ? '<span>/</span>' : ''}
        ${c.current
          ? `<span class="ws-crumb-current">${esc(c.label)}</span>`
          : `<button type="button" class="ws-crumb-btn" data-ws-route="${esc(c.routeId)}">${esc(c.label)}</button>`}
      `).join('');
    }

    const routeMeta = global.WS_ROUTE_INDEX[nav.activeRoute];
    const headerEl = document.getElementById('wsPageHeader');
    if (headerEl) {
      if (!routeMeta) {
        headerEl.classList.add('hidden');
      } else {
        headerEl.classList.remove('hidden');
        headerEl.innerHTML = `
          <div>
            <p class="q-eyebrow">${esc(isEn ? routeMeta.catEn : routeMeta.catPt)}</p>
            <h1 style="margin:0; font-size:20px;">${esc(isEn ? routeMeta.en : routeMeta.pt)}</h1>
            <p class="muted" style="margin-top:4px;">${esc(isEn ? routeMeta.descEn : routeMeta.descPt)}</p>
          </div>
          <span class="badge ${routeMeta.lens === 'executive' ? 'badge-cyan' : routeMeta.lens === 'technical' ? 'badge-indigo' : 'badge-teal'} mono">${esc(routeMeta.lens.toUpperCase())}</span>
        `;
      }
    }

    // 4. Mount either Custom Focused Slice OR Preserved Legacy Technical Tab
    const customStage = document.getElementById('wsCustomStage');
    const legacyPanelsWrap = document.getElementById('wsLegacyPanels');
    const useTab = routeMeta && routeMeta.renderer && routeMeta.renderer.type === 'tab';

    if (useTab) {
      if (customStage) {
        customStage.classList.add('hidden');
        customStage.innerHTML = '';
      }
      if (legacyPanelsWrap) legacyPanelsWrap.classList.remove('hidden');
      const targetTab = routeMeta.renderer.tab;
      document.querySelectorAll('.tab-panel').forEach(p => {
        p.classList.toggle('hidden', p.id !== 'tab-' + targetTab);
      });
      if (targetTab === 'guide') enhanceReadmeCollapsible(ctx);
    } else {
      if (legacyPanelsWrap) {
        legacyPanelsWrap.classList.remove('hidden');
        document.querySelectorAll('.tab-panel').forEach(p => p.classList.add('hidden'));
      }
      if (customStage) {
        customStage.classList.remove('hidden');
        renderCustomDestination(ctx, nav.activeRoute, customStage);
      }
    }

    // 5. Search Modal
    const searchWrap = document.getElementById('wsSearchModalWrap');
    if (searchWrap) searchWrap.innerHTML = renderSearchModalHtml(ctx);

    bindWorkspaceEvents(ctx);
    if (global.WS_SCROLL_MANAGER) {
      global.WS_SCROLL_MANAGER.enhanceHorizontalScroll(document.getElementById('wsMain'));
    }
  }

  function bindWorkspaceEvents(ctx) {
    const { state } = ctx;
    const nav = getNavState(state);

    document.querySelectorAll('[data-ws-route]').forEach(btn => {
      btn.addEventListener('click', () => navigateTo(btn.dataset.wsRoute));
    });

    document.querySelectorAll('[data-ws-folder]').forEach(btn => {
      btn.addEventListener('click', () => {
        const fid = btn.dataset.wsFolder;
        const idx = nav.expandedFolders.indexOf(fid);
        if (idx >= 0) nav.expandedFolders.splice(idx, 1);
        else nav.expandedFolders.push(fid);
        ctx.saveState();
        renderWorkspaceShell();
      });
    });

    const sbToggle = document.getElementById('wsSidebarToggleBtn');
    if (sbToggle) {
      sbToggle.addEventListener('click', () => {
        nav.sidebarCollapsed = !nav.sidebarCollapsed;
        ctx.saveState();
        renderWorkspaceShell();
      });
    }

    const mobBtn = document.getElementById('wsMobileMenuBtn');
    if (mobBtn) {
      mobBtn.addEventListener('click', () => {
        drawerOpen = true;
        if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(true);
        renderWorkspaceShell();
      });
    }

    const closeDrawer = () => {
      drawerOpen = false;
      if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(false);
      renderWorkspaceShell();
    };
    const drClose = document.getElementById('wsDrawerCloseBtn');
    const drBack = document.getElementById('wsDrawerBackdrop');
    if (drClose) drClose.addEventListener('click', closeDrawer);
    if (drBack) drBack.addEventListener('click', closeDrawer);

    const langEn = document.getElementById('wsLangEnBtn');
    const langPt = document.getElementById('wsLangPtBtn');
    if (langEn) langEn.addEventListener('click', () => { document.getElementById('langEnBtn')?.click(); });
    if (langPt) langPt.addEventListener('click', () => { document.getElementById('langPtBtn')?.click(); });

    const themeBtn = document.getElementById('wsThemeBtn');
    if (themeBtn) themeBtn.addEventListener('click', () => { document.getElementById('themeBtn')?.click(); });

    const lensExec = document.getElementById('wsLensExecBtn');
    const lensTech = document.getElementById('wsLensTechBtn');
    if (lensExec) lensExec.addEventListener('click', () => {
      nav.lens = 'executive';
      navigateTo(nav.activeRoute === 'cover' ? 'overview/executive-summary' : nav.activeRoute);
    });
    if (lensTech) lensTech.addEventListener('click', () => {
      nav.lens = 'technical';
      navigateTo(nav.activeRoute === 'cover' ? 'engineering/architecture' : nav.activeRoute);
    });

    const toolsBtn = document.getElementById('wsToolsBtn');
    if (toolsBtn) {
      toolsBtn.addEventListener('click', e => {
        e.stopPropagation();
        toolsOpen = !toolsOpen;
        document.getElementById('wsToolsMenu')?.classList.toggle('hidden', !toolsOpen);
        toolsBtn.setAttribute('aria-expanded', toolsOpen ? 'true' : 'false');
      });
    }

    document.querySelectorAll('[data-ws-proxy]').forEach(btn => {
      btn.addEventListener('click', () => {
        const targetId = btn.dataset.wsProxy;
        const targetEl = document.getElementById(targetId);
        if (targetEl) targetEl.click();
        if (targetId === 'resetBtn') {
          btn.textContent = targetEl.textContent;
          return;
        }
        toolsOpen = false;
        document.getElementById('wsToolsMenu')?.classList.add('hidden');
      });
    });

    // Search trigger & modal controls
    const srBtn = document.getElementById('wsSearchTriggerBtn');
    if (srBtn) {
      srBtn.addEventListener('click', () => openSearchModal());
    }
    const srBack = document.getElementById('wsSearchBackdrop');
    if (srBack) {
      srBack.addEventListener('click', e => {
        if (e.target === srBack) closeSearchModal();
      });
    }
    const srClose = document.getElementById('wsSearchCloseBtn');
    if (srClose) srClose.addEventListener('click', closeSearchModal);

    const srInp = document.getElementById('wsSearchInput');
    if (srInp) {
      srInp.addEventListener('input', () => {
        searchQuery = srInp.value;
        searchFocusIdx = -1;
        renderWorkspaceShell();
        const fresh = document.getElementById('wsSearchInput');
        if (fresh) {
          fresh.focus();
          fresh.setSelectionRange(fresh.value.length, fresh.value.length);
        }
      });
      srInp.addEventListener('keydown', e => {
        const hits = document.querySelectorAll('.ws-search-hit');
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          searchFocusIdx = Math.min(hits.length - 1, searchFocusIdx + 1);
          hits.forEach((h, i) => h.classList.toggle('focused', i === searchFocusIdx));
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          searchFocusIdx = Math.max(0, searchFocusIdx - 1);
          hits.forEach((h, i) => h.classList.toggle('focused', i === searchFocusIdx));
        } else if (e.key === 'Enter') {
          const picked = hits[Math.max(0, searchFocusIdx)];
          if (picked && picked.dataset.searchRoute) {
            e.preventDefault();
            navigateTo(picked.dataset.searchRoute);
          }
        } else if (e.key === 'Escape') {
          e.preventDefault();
          closeSearchModal();
        }
      });
    }

    document.querySelectorAll('[data-search-route]').forEach(btn => {
      btn.addEventListener('click', () => navigateTo(btn.dataset.searchRoute));
    });

    // Interactive chart metric / pipeline / walkthrough buttons inside customStage
    document.querySelectorAll('[data-ws-monthly]').forEach(btn => {
      btn.addEventListener('click', () => {
        customMonthlyMetric = btn.dataset.wsMonthly;
        renderWorkspaceShell();
      });
    });
    document.querySelectorAll('[data-ws-pipe]').forEach(btn => {
      btn.addEventListener('click', () => {
        activePipelineIdx = Number(btn.dataset.wsPipe) || 0;
        renderWorkspaceShell();
      });
    });
    const stBtn = document.getElementById('wsGuidedStepBtn');
    if (stBtn) stBtn.addEventListener('click', () => { guidedHarnessStep = guidedHarnessStep >= 6 ? 1 : guidedHarnessStep + 1; renderWorkspaceShell(); });
    const rsBtn = document.getElementById('wsGuidedResetBtn');
    if (rsBtn) rsBtn.addEventListener('click', () => { guidedHarnessStep = 1; renderWorkspaceShell(); });
  }

  function openSearchModal() {
    searchOpen = true;
    searchFocusIdx = -1;
    if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(true);
    renderWorkspaceShell();
    const inp = document.getElementById('wsSearchInput');
    if (inp) setTimeout(() => inp.focus(), 20);
  }

  function closeSearchModal() {
    searchOpen = false;
    if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(false);
    renderWorkspaceShell();
  }

  document.addEventListener('click', e => {
    if (toolsOpen && !e.target.closest('.ws-tools-anchor')) {
      toolsOpen = false;
      document.getElementById('wsToolsMenu')?.classList.add('hidden');
    }
  });

  document.addEventListener('keydown', e => {
    const tag = (e.target && e.target.tagName) || '';
    const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(tag);
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (searchOpen) closeSearchModal();
      else openSearchModal();
    } else if (!typing && e.key === '/') {
      e.preventDefault();
      openSearchModal();
    } else if (e.key === 'Escape') {
      if (searchOpen) closeSearchModal();
      else if (drawerOpen) {
        drawerOpen = false;
        if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(false);
        renderWorkspaceShell();
      } else if (toolsOpen) {
        toolsOpen = false;
        document.getElementById('wsToolsMenu')?.classList.add('hidden');
      }
    }
  });

  global.addEventListener('hashchange', () => {
    const hashRoute = global.WS_NAV_HELPERS.parseHashRoute();
    if (hashRoute) {
      navigateTo(hashRoute, { skipHashUpdate: true });
    }
  });

  function initWorkspaceFromUrlOrState() {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    const nav = getNavState(ctx.state);
    const hashRoute = global.WS_NAV_HELPERS.parseHashRoute();
    // Respect directly requested URL hash; otherwise restore persisted safe destination
    const startRoute = hashRoute || global.WS_NAV_HELPERS.resolveRoute(nav.activeRoute, 'cover');
    navigateTo(startRoute, { skipHashUpdate: !hashRoute });
  }

  global.WS_NAV = {
    navigateTo,
    openSearchModal,
    closeSearchModal
  };
  global.__renderWorkspaceShell = renderWorkspaceShell;
  global.__initWorkspace = initWorkspaceFromUrlOrState;
  global.__goTab = function (tabId) {
    const targetRoute = global.WS_NAV_HELPERS.mapLegacyTabToRoute(tabId);
    navigateTo(targetRoute);
  };
})(window);

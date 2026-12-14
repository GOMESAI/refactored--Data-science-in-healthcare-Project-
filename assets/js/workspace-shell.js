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

        ${m.hasHistorical && (m.histYears || []).length ? (() => {
          const histYears = m.histYears || [];
          const maxYearCapV = Math.max(1, ...histYears.map(y => Number(y.chapter_v_aihs || 0)));
          const histHl = m.histHighlights || {};
          const peakYr = histHl.peak_year_chapter_v || {};
          const pandList = m.histPandemic || [];
          const fact = m.histFactorial || {};
          const sexD = fact.sex_distribution || {};
          const urgD = (fact.care_urgency || {}).chapter_v || {};
          const flowD = (fact.territorial_flow || {}).chapter_v || {};
          const mortD = fact.mortality || {};
          const losBkts = (fact.los_buckets || {}).chapter_v || [];
          const maxLosBkt = Math.max(1, ...losBkts.map(b => Number(b.count || 0)));
          const totHistAcc = Number((m.histRec || {}).final_validated || 46134);
          const totHistCapV = Number((m.histEpidemio && m.histEpidemio.chapter_v_by_age ? m.histEpidemio.chapter_v_by_age.total_chapter_v_primary_aihs : 715));

          return `
            <div class="grid-2">
              <div class="q-card">
                <h3>${isEn ? `7. Historical Evolution (2015–2025 · ${m.histMonthsValidated}/132 Months)` : `7. Evolução Histórica (2015–2025 · ${m.histMonthsValidated}/132 Meses)`}</h3>
                <p class="muted">${isEn ? `11-year consolidated Chapter V hospital series (n=${totHistCapV.toLocaleString()} out of ${totHistAcc.toLocaleString()} 0–17 AIHs). Peak year: ${peakYr.year || 2025} (${peakYr.chapter_v_aihs || 125} AIHs).` : `Série histórica consolidada de 11 anos do Cap. V (n=${totHistCapV.toLocaleString()} de ${totHistAcc.toLocaleString()} AIHs 0–17). Ano de pico: ${peakYr.year || 2025} (${peakYr.chapter_v_aihs || 125} AIHs).`}</p>
                ${chartMetaBarHtml(esc, isEn, {
                  population: '0–17 MOC Residents',
                  period: '2015–2025 (132m)',
                  unit: 'Chapter V AIHs / yr',
                  denominator: `n=${totHistCapV.toLocaleString()} Cap.V`
                })}
                <div class="month-chart-wrap" style="grid-template-columns:repeat(11,minmax(24px,1fr)); gap:4px;">
                  ${histYears.map(yr => {
                    const v = Number(yr.chapter_v_aihs || 0);
                    const hPct = Math.max(8, Math.round((v / maxYearCapV) * 100));
                    const isPeak = v === maxYearCapV;
                    return `
                      <div class="month-col" title="${yr.year}: ${v} Cap. V (${yr.accepted_aihs} 0–17)">
                        <span class="month-val mono" style="font-size:10px; color:${isPeak ? 'var(--viz-emerald)' : 'var(--text)'};">${v}</span>
                        <div class="month-bar-area"><div class="month-bar ${isPeak ? 'peak' : ''}" style="height:${hPct}%"></div></div>
                        <span class="month-lbl mono" style="font-size:10px;">${String(yr.year).slice(-2)}</span>
                      </div>
                    `;
                  }).join('')}
                </div>
                ${pandList.length ? `
                  <div class="grid-3" style="margin-top:10px;">
                    ${pandList.map(p => `
                      <div class="subcard" style="padding:8px 10px;">
                        <p class="kpi-lbl" style="font-size:10.5px;">${esc(isEn ? p.labelEn : p.labelPt)}</p>
                        <p class="mono" style="margin:2px 0; font-weight:700; font-size:14px;">${Number(p.chapter_v_aihs || 0)} AIHs</p>
                        <p class="muted mono" style="font-size:11px;">${Number(p.mean_annual_cap_v || 0)}/yr · ${Number(p.chapter_v_share_pct || 0)}%</p>
                      </div>
                    `).join('')}
                  </div>
                ` : ''}
              </div>

              <div class="q-card">
                <h3>${isEn ? '8. Factorial Care Profile: Sex Inversion, Urgency & LOS' : '8. Perfil Fatorial: Inversão Sexual, Urgência & Permanência'}</h3>
                <p class="muted">${isEn ? 'Female share shifts from 46.5% overall to 63.1% in Chapter V and 80.9% in Depressive Episodes (F32–F33). Zero Cap. V deaths recorded.' : 'Participação feminina salta de 46,5% no geral para 63,1% no Cap. V e 80,9% em F32–F33. Zero óbitos hospitalares no Cap. V.'}</p>
                ${chartMetaBarHtml(esc, isEn, {
                  population: '2015–2025 Series',
                  period: '132m Validated',
                  unit: '% Share & AIH counts',
                  denominator: `n=${totHistCapV.toLocaleString()} Cap.V`
                })}
                <div style="display:flex; flex-direction:column; gap:7px; margin-bottom:10px;">
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Female share · All Pediatric (0–17)' : 'Sexo Feminino · Geral Pediátrico'}</span><strong class="mono">${((sexD.all_pediatric || {}).female_pct || 0)}%</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-cyan" style="width:${((sexD.all_pediatric || {}).female_pct || 0)}%;"></div></div>
                  </div>
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Female share · Chapter V (F00–F99)' : 'Sexo Feminino · Capítulo V'}</span><strong class="mono">${((sexD.chapter_v || {}).female_pct || 0)}%</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-indigo" style="width:${((sexD.chapter_v || {}).female_pct || 0)}%;"></div></div>
                  </div>
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Female share · Depressive (F32–F33)' : 'Sexo Feminino · Depressivos (F32–F33)'}</span><strong class="mono">${((sexD.depressive_f32_f33 || {}).female_pct || 0)}%</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-rose" style="width:${((sexD.depressive_f32_f33 || {}).female_pct || 0)}%;"></div></div>
                  </div>
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Urgency Care (CAR_INT=02) · Cap. V' : 'Atendimento de Urgência (CAR_INT=02)'}</span><strong class="mono">${urgD.urgency_pct || 0}%</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-amber" style="width:${urgD.urgency_pct || 0}%;"></div></div>
                  </div>
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Local Hospital Retention (MUNIC_MOV=314330)' : 'Retenção Local em Montes Claros'}</span><strong class="mono">${flowD.in_munic_pct || 0}%</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-emerald" style="width:${flowD.in_munic_pct || 0}%;"></div></div>
                  </div>
                </div>
                <div style="border-top:1px dashed var(--border); padding-top:8px; display:flex; flex-wrap:wrap; gap:6px;">
                  ${losBkts.map(b => `<span class="badge badge-muted mono">${esc(b.bucket)}: ${b.count} (${b.pct}%)</span>`).join('')}
                  <span class="badge badge-success mono">${isEn ? 'Cap. V Deaths' : 'Óbitos Cap.V'}: ${Number(mortD.chapter_v_deaths || 0)} (${Number(mortD.chapter_v_rate_pct || 0)}%)</span>
                </div>
              </div>
            </div>
          `;
        })() : ''}
      </div>
    `;
  }

  function renderCoverSection(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    const originText = cfg.projectOriginConception
      ? esc(cfg.projectOriginConception)
      : (isEn ? `Pending confirmation · Earliest Git commit: ${cfg.firstGitCommitDate}` : `Concepção pendente · Primeiro commit Git: ${cfg.firstGitCommitDate}`);
    const histRec = m.histRec || {};
    const histCapV = Number(((m.histEpidemio || {}).chapter_v_by_age || {}).total_chapter_v_primary_aihs || 0);
    const totalAccDisplay = m.hasHistorical ? Number(histRec.final_validated || 0) : m.annualAccepted;
    const totalCapVDisplay = m.hasHistorical ? histCapV : m.annualCapV;
    const wh = m.warehouseSummary || {};
    const whReconciled = Boolean(wh.sql_vs_python_reconciled);

    return `
      <section class="ws-cover-hero">
        <div class="badges" style="margin-bottom:10px;">
          <span class="badge badge-cyan mono">${esc(cfg.releaseVersion || 'v4.0.0')}</span>
          <span class="badge badge-indigo">DATASUS · SIH/SUS</span>
          <span class="badge badge-teal">Montes Claros/MG · 0–17</span>
          <span class="badge badge-muted">${esc(isEn ? cfg.ownershipEn : cfg.ownershipPt)}</span>
        </div>
        <h1 class="ws-cover-title">${esc(cfg.officialTitle)}</h1>
        <p class="ws-cover-sub">${esc(isEn ? cfg.subtitleEn : cfg.subtitlePt)}</p>
        <p style="margin:10px 0 0; color:var(--muted); max-width:78ch; line-height:1.6;">
          ${isEn
            ? 'An open, reproducible healthcare data engineering and epidemiological research platform transforming Brazilian public hospitalization microdata (RD*.dbc) across 2015–2025 into an audited SQLite Star Schema, Power BI semantic package, and stage-reconciled bilingual evidence.'
            : 'Plataforma aberta e reproduzível de engenharia de dados e análise epidemiológica que transforma microdados hospitalares públicos do SUS (RD*.dbc) de 2015–2025 em um Star Schema SQLite auditado, pacote semântico Power BI e evidências bilíngues reconciliadas.'}
        </p>

        <div class="ws-kpi-grid" style="margin-top:18px;">
          <div class="kpi-tile accent-cyan">
            <p class="kpi-lbl">${isEn ? '2015–2025 Full Series' : 'Série Completa 2015–2025'}</p>
            <p class="kpi-num mono">${m.covValidated}/${m.covTotal}</p>
            <p class="muted">${m.covComplete ? (isEn ? '132/132 months validated (Mode 3)' : '132/132 meses validados (Modo 3)') : (isEn ? `${m.covPending} pending verification` : `${m.covPending} pendentes`)}</p>
          </div>
          <div class="kpi-tile accent-indigo">
            <p class="kpi-lbl">${isEn ? 'Validated 0–17 AIHs' : 'AIHs 0–17 Validadas'}</p>
            <p class="kpi-num mono">${totalAccDisplay.toLocaleString()}</p>
            <p class="muted">${isEn ? `${totalCapVDisplay.toLocaleString()} Cap. V · zero dup N_AIH` : `${totalCapVDisplay.toLocaleString()} Cap. V · N_AIH únicos`}</p>
          </div>
          <div class="kpi-tile accent-teal">
            <p class="kpi-lbl">${isEn ? 'SQL Warehouse & BI' : 'SQL Star Schema & BI'}</p>
            <p class="kpi-num mono" style="font-size:18px;">${whReconciled ? 'SQL == Python' : 'Star Schema'}</p>
            <p class="muted">${whReconciled ? `5 dims · 2 facts · 7 BI views · bi/` : (isEn ? 'SQLite + Power BI DAX/M ready' : 'SQLite + DAX/Power Query M')}</p>
          </div>
          <div class="kpi-tile accent-emerald">
            <p class="kpi-lbl">${isEn ? 'Automated QA Suite' : 'Suíte Automatizada'}</p>
            <p class="kpi-num mono">${cfg.automatedTestCount || 62}</p>
            <p class="muted">${isEn ? 'Pytest checks + SHA-256 manifest' : 'Testes Pytest + manifesto SHA-256'}</p>
          </div>
        </div>

        <div class="ws-status-grid" style="margin-top:14px;">
          <div class="kpi-tile accent-teal" style="padding:10px 12px;">
            <p class="kpi-lbl">${isEn ? 'Engineering & Power BI' : 'Engenharia & Power BI'}</p>
            <span class="badge badge-cyan" style="align-self:flex-start;">${isEn ? 'In Development (.pbix)' : 'Em Desenvolvimento (.pbix)'}</span>
          </div>
          <div class="kpi-tile accent-emerald" style="padding:10px 12px;">
            <p class="kpi-lbl">${isEn ? '2015–2025 Historical' : 'Série Histórica 2015–2025'}</p>
            <span class="badge ${m.covComplete ? 'badge-success' : 'badge-warning'}" style="align-self:flex-start;">${m.covComplete ? (isEn ? `Validated (${m.covValidated}/${m.covTotal})` : `Validada (${m.covValidated}/${m.covTotal})`) : (isEn ? `Pending (${m.covPending}/${m.covTotal})` : `Pendente (${m.covPending}/${m.covTotal})`)}</span>
          </div>
          <div class="kpi-tile accent-indigo" style="padding:10px 12px;">
            <p class="kpi-lbl">${isEn ? 'SQL Star Schema' : 'Star Schema SQLite'}</p>
            <span class="badge ${whReconciled ? 'badge-success' : 'badge-warning'}" style="align-self:flex-start;">${whReconciled ? (isEn ? 'Reconciled (10/10)' : 'Reconciliado (10/10)') : (isEn ? 'Pending Build' : 'Aguardando Carga')}</span>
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
            <p class="muted">${isEn ? 'Explore problem relevance, DATASUS origin, interactive 6-stage pipeline, 2015–2025 & 2024 visualizations, factorial profile, limitations, and roadmap.' : 'Explore a relevância, origem no DATASUS, pipeline visual, gráficos de 2015–2025 e 2024, perfil fatorial e limitações metodológicas.'}</p>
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
            <p class="muted">${isEn ? 'Inspect the Extraction Harness, SQLite Star Schema, Power BI DAX/M package (bi/), 10+3 dictionary, README, checklists, and JSONL logs.' : 'Inspecione o Extraction Harness, Star Schema SQLite, pacote Power BI (bi/), dicionário 10+3, README e logs reais JSONL.'}</p>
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
            <p class="muted">Python 3.12 · Pandas · PyArrow · SQLite Star Schema · Pytest (${cfg.automatedTestCount || 62}) · Streamlit · Power BI (bi/)</p>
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
      const wh = m.warehouseSummary || {};
      mountEl.innerHTML = `
        <div class="q-card glow">
          <div class="sec-head">
            <div>
              <h2>${isEn ? 'Verified Project Status, Modes (1–3) & 2015–2025 Coverage' : 'Status Real, Modos (1–3) & Cobertura 2015–2025'}</h2>
              <p class="muted">${isEn ? 'Clear separation between validated 2015–2025 outputs, SQL Warehouse reconciliation, and planned Power BI .pbix visual authoring.' : 'Separação transparente entre série 2015–2025 validada, reconciliação SQL e diagramação do painel .pbix.'}</p>
            </div>
            <span class="badge ${m.mode3Locked ? 'badge-warning' : 'badge-success'} mono">MODE 3: ${m.mode3Locked ? 'YAML LOCKED' : 'CLI GATED (ENABLED)'}</span>
          </div>
          <div class="ws-kpi-grid" style="margin-bottom:14px;">
            <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Validated Months' : 'Meses Validados'}</p><p class="kpi-num mono">${m.covValidated}/${m.covTotal}</p><p class="muted">${m.covComplete ? (isEn ? 'Full 2015–2025 series (zero gaps)' : 'Série completa 2015–2025') : esc((cov.validated_competencies || []).slice(0, 4).join(', '))}</p></div>
            <div class="kpi-tile accent-teal"><p class="kpi-lbl">SQLite Warehouse</p><p class="kpi-num mono" style="font-size:17px;">${wh.sql_vs_python_reconciled ? 'SQL == Python' : 'Star Schema'}</p><p class="muted">${wh.fact_rows ? `${Number(wh.fact_rows).toLocaleString()} facts · ${wh.queries_verified || 10} queries` : '5 dims · 2 facts · 7 views'}</p></div>
            <div class="kpi-tile accent-cyan"><p class="kpi-lbl">Mode 1 &amp; Mode 2</p><p class="kpi-num">${isEn ? 'Active' : 'Ativo'}</p><p class="muted">${isEn ? 'Local .dbc / single-month & annual' : '.dbc local / mensal e anual'}</p></div>
            <div class="kpi-tile accent-indigo"><p class="kpi-lbl">Mode 3 · 2015–2025</p><p class="kpi-num">${m.covComplete ? (isEn ? 'Validated' : 'Validado') : (isEn ? 'Controlled' : 'Controlado')}</p><p class="muted">${isEn ? 'CLI confirmation phrase required' : 'Exige confirmação explícita na CLI'}</p></div>
          </div>
          <div class="btn-row">
            <button type="button" class="btn-primary" data-ws-route="audit/harness-demo">${isEn ? 'Open Extraction Harness Sandbox →' : 'Abrir Sandbox do Harness →'}</button>
            <button type="button" data-ws-route="engineering/sql">${isEn ? 'Open SQL Star Schema & Power BI →' : 'Abrir SQL Star Schema & Power BI →'}</button>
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

    if (key === 'sql-modeling') {
      const wh = m.warehouseSummary || {};
      const checks = Array.isArray(wh.reconciliation_checks) ? wh.reconciliation_checks : [];
      const tblCounts = wh.table_counts || {};
      const repoBlob = 'https://github.com/GOMESAI/refactored--Data-science-in-healthcare-Project-/blob/main';
      const starTables = [
        ['dim_calendar', isEn ? 'Monthly/quarterly calendar (2015–2025) & pandemic phase' : 'Calendário mensal/trimestral e fase pandêmica', tblCounts.dim_calendar],
        ['dim_age_stratum', isEn ? '5 normalized pediatric age strata (COD_IDADE)' : '5 faixas etárias pediátricas normalizadas', tblCounts.dim_age_stratum],
        ['dim_icd10_group', isEn ? 'Mutually exclusive Chapter V subgroups & X60–X84' : 'Subgrupos Cap. V mutuamente exclusivos e X60–X84', tblCounts.dim_icd10_group],
        ['dim_aih_type', isEn ? 'Administrative IDENT domain (1 = Normal, 5 = Long-Stay)' : 'Domínio IDENT oficial (1 = Normal, 5 = Longa Perm.)', tblCounts.dim_aih_type],
        ['dim_clinical_plausibility', isEn ? 'Plausibility flags (PLAUSIBLE, ANOMALY, REVIEW)' : 'Sinalizadores clínico-etários sem deleção bruta', tblCounts.dim_clinical_plausibility],
        ['fact_aih_admissions', isEn ? 'LGPD-pseudonymized AIH grain (SHA-256 hash ID, zero PII)' : 'Tabela fato AIH pseudonimizada via SHA-256 (zero PII)', tblCounts.fact_aih_admissions],
        ['fact_secondary_diagnoses', isEn ? 'Normalized DIAGSEC1..9 & TPDISEC positions' : 'Diagnósticos secundários DIAGSEC1..9 e TPDISEC', tblCounts.fact_secondary_diagnoses]
      ];
      mountEl.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:14px;">
          <div class="q-card glow">
            <div class="sec-head">
              <div>
                <p class="q-eyebrow">${isEn ? 'Stage 2 & Stage 3 Integration' : 'Integração Etapas 2 e 3'}</p>
                <h2>${isEn ? 'SQLite Star Schema & Power BI Semantic Package' : 'Star Schema SQLite & Pacote Semântico Power BI'}</h2>
                <p class="muted">${isEn ? 'Built directly by Python ETL via src/sql_warehouse.py with LGPD-pseudonymized keys (no raw 13-digit N_AIH, full NASC, CEP, or CPF_AUT) and 14 Parquet/CSV exports for Power BI.' : 'Construído pelo Python via src/sql_warehouse.py com chaves pseudonimizadas LGPD (zero N_AIH, NASC, CEP ou CPF_AUT) e 14 arquivos Parquet/CSV para Power BI.'}</p>
              </div>
              <span class="badge ${wh.sql_vs_python_reconciled ? 'badge-success' : 'badge-warning'} mono">${wh.sql_vs_python_reconciled ? 'SQL == PYTHON: RECONCILED' : 'SCHEMA IMPLEMENTED'}</span>
            </div>
            <div class="ws-kpi-grid" style="margin-bottom:14px;">
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">Star Schema</p><p class="kpi-num mono">5 + 2</p><p class="muted">${isEn ? '5 Dimensions + 2 Fact tables' : '5 Dimensões + 2 Fatos'}</p></div>
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">fact_aih_admissions</p><p class="kpi-num mono">${Number(tblCounts.fact_aih_admissions || 0).toLocaleString()}</p><p class="muted">${Number(tblCounts.fact_secondary_diagnoses || 0).toLocaleString()} secondary diag rows</p></div>
              <div class="kpi-tile accent-teal"><p class="kpi-lbl">Power BI Views</p><p class="kpi-num mono">${(wh.bi_views || []).length || 7}</p><p class="muted">${wh.exported_file_count || 14} Parquet/CSV artifacts</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'SQL Queries Verified' : 'Queries Validadas'}</p><p class="kpi-num mono">${wh.queries_verified || 10}/10</p><p class="muted">LGPD: ${String(wh.lgpd_pseudonymized !== false)}</p></div>
            </div>
            <div class="table-wrap">
              <table class="responsive-cards">
                <thead><tr><th>Table</th><th>Role</th><th>Rows</th></tr></thead>
                <tbody>
                  ${starTables.map(([tName, tDesc, tCnt]) => `<tr><td data-label="Table" class="mono"><strong>${esc(tName)}</strong></td><td data-label="Role">${esc(tDesc)}</td><td data-label="Rows" class="mono">${tCnt != null ? Number(tCnt).toLocaleString() : '—'}</td></tr>`).join('')}
                </tbody>
              </table>
            </div>
          </div>

          ${checks.length ? `
            <div class="q-card">
              <h3>${isEn ? 'SQL == Python Mathematical Reconciliation Matrix (Live Warehouse Output)' : 'Matriz de Reconciliação SQL == Python (Execução Real)'}</h3>
              <div class="table-wrap" style="margin-top:8px;">
                <table class="responsive-cards">
                  <thead><tr><th>Metric</th><th>SQL (SQLite)</th><th>Python (Pandas)</th><th>Status</th></tr></thead>
                  <tbody>
                    ${checks.map(c => `<tr><td data-label="Metric" class="mono">${esc(c.metric)}</td><td data-label="SQL" class="mono">${esc(String(c.sql))}</td><td data-label="Python" class="mono">${esc(String(c.python))}</td><td data-label="Status"><span class="badge ${c.match ? 'badge-success' : 'badge-danger'} mono">${c.match ? 'MATCH ✓' : 'MISMATCH'}</span></td></tr>`).join('')}
                  </tbody>
                </table>
              </div>
            </div>
          ` : ''}

          <div class="q-card">
            <h3>${isEn ? 'Versioned SQL & Power BI Repository Artifacts' : 'Artefatos Versionados (SQL & Power BI)'}</h3>
            <p class="muted">${isEn ? 'Inspect all DDL, analytical SQL queries, DAX measures, Power Query M ingestion, and Quantum JSON theme files directly on GitHub.' : 'Inspecione DDL, queries analíticas SQL, medidas DAX, scripts Power Query M e o tema Quantum JSON diretamente no GitHub.'}</p>
            <div class="btn-row" style="margin-top:10px;">
              <a class="btn-primary" style="text-decoration:none; padding:7px 12px; border-radius:8px;" href="${repoBlob}/sql/schema.sql" target="_blank" rel="noopener noreferrer">sql/schema.sql ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/sql/views_powerbi.sql" target="_blank" rel="noopener noreferrer">sql/views_powerbi.sql ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/sql/epidemiological_queries.sql" target="_blank" rel="noopener noreferrer">sql/epidemiological_queries.sql ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/bi/dax_measures.dax" target="_blank" rel="noopener noreferrer">bi/dax_measures.dax ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/bi/power_query_m/load_star_schema.pq" target="_blank" rel="noopener noreferrer">bi/load_star_schema.pq ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/bi/theme_quantum_sihsus.json" target="_blank" rel="noopener noreferrer">bi/theme_quantum_sihsus.json ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/bi/POWERBI_INTEGRATION_GUIDE.md" target="_blank" rel="noopener noreferrer">bi/POWERBI_INTEGRATION_GUIDE.md ↗</a>
            </div>
            <pre class="mono" style="margin-top:12px;">python -m acquisition.cli build-warehouse --uf MG --historical</pre>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'build-journal') {
      const repoBlob = 'https://github.com/GOMESAI/refactored--Data-science-in-healthcare-Project-/blob/main';
      const milestones = [
        ['1 · 2026-11-28 → 12-07', isEn ? 'Smartphone Draft → Desktop & GitHub' : 'Rascunho no Celular → PC & GitHub', isEn ? 'Initial study spreadsheet started on smartphone (Nov 28), migrated to desktop (Dec 3), published to GitHub (Dec 7) alongside DIO/Itaú Java+IA (22%).' : 'Planilha inicial no smartphone (28/11), migração ao PC (03/12) e primeiros commits no GitHub (07/12), conectado ao bootcamp Itaú + DIO (22%).'],
        ['2 · 2026-12-08 → 12-09', isEn ? 'Extraction Harness & 407-AIH Pilot' : 'Extraction Harness & Piloto (407 AIHs)', isEn ? 'Replaced manual Excel workflow with modular Python ETL + controlled DATASUS FTP pilot (RDMG2401.dbc: 122,143 -> 407 AIHs) and human review.' : 'Substituição de planilhas por pipeline Python modular + coleta controlada do piloto (RDMG2401.dbc: 122.143 -> 407 AIHs) com homologação humana.'],
        ['3 · 2026-12-10', isEn ? 'Reconciliation & IT_SIHSUS_1603 Rigor' : 'Reconciliação & Rigor IT_SIHSUS_1603', isEn ? 'Fixed stage exclusion formulas, cross-checked IDENT/SEQ_AIH5 against official DATASUS layout docs, and added mobile cards + A4 PDF print.' : 'Correção matemática das exclusões por etapa, conferência oficial de IDENT/SEQ_AIH5 no layout DATASUS e responsividade A4/mobile.'],
        ['4 · 2026-12-12', isEn ? '2024 Annual Cohort (5,281 AIHs)' : 'Coorte Anual 2024 (5.281 AIHs)', isEn ? 'Consolidated 12/12 monthly competencies of MG/2024 with Chapter V x Age, DIAGSEC1..9, DIAS_PERM, and Apache-2.0/security governance.' : 'Consolidação dos 12 meses de 2024 (115 Cap. V) com cruzamentos CID-10 × Idade, DIAGSEC1..9, DIAS_PERM e governança Apache-2.0.'],
        ['5 · 2026-12-13 (v3.0)', isEn ? 'Quantum Research Workspace' : 'Workspace Quantum & Busca Global', isEn ? 'Unified navigation into a 5-folder hierarchical directory with Executive/Technical lenses, global Ctrl+K search, and color-coded visualizations.' : 'Navegação unificada em diretório de 5 pastas estilo GitHub Settings, jornadas Executiva/Técnica, busca Ctrl+K e gráficos comparativos.'],
        ['6 · 2026-12-13 (v3.1)', isEn ? 'Human Clinical Audit Catch (<1y F328)' : 'Auditoria Humana (<1a F328 & Vigilância)', isEn ? 'Manual testing caught a broken analytics shortcut and an implausible <1y F328 record, driving non-destructive plausibility rules & Y10–Y34/T36–T50 layers.' : 'Auditoria manual própria identificou falha no atalho e AIH anômala de <1 ano com F328, originando regras não destrutivas e camadas Y10–Y34/T36–T50.'],
        ['7 · 2026-12-13 (v4.0)', isEn ? 'English Repo, SQLite Star Schema, BI & 2015–2025' : 'SQLite Star Schema, Power BI & Série 2015–2025', isEn ? '100% English repo structure (bilingual UI preserved), verified SQL==Python Star Schema, Power BI bi/ package, factorial profile, and 132/132 months (46,134 AIHs).' : 'Estrutura em inglês para recrutadores, Star Schema SQL==Python, pacote Power BI (bi/), análise fatorial e série completa 2015–2025 (46.134 AIHs).']
      ];
      mountEl.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:14px;">
          <div class="q-card glow">
            <div class="sec-head">
              <div>
                <p class="q-eyebrow">${isEn ? '1st-Person Narrative · Honest Transition Portfolio' : 'Relato em 1ª Pessoa · Transição de Carreira Honesta'}</p>
                <h2>${isEn ? 'Build Journal, Prompt Engineering & ICMJE/CRediT AI Provenance' : 'Diário de Construção, Engenharia de Prompt & Proveniência Científica'}</h2>
                <p class="muted">${isEn ? 'How I—a public healthcare Nursing Technician (8+ yrs, HUCF/SUS), freshman ADS student, AI evaluator (Outlier/OneForma), and DIO/Itaú student (English A2 in remote course)—built and audited this system with AI coding assistance.' : 'Como eu — Técnico em Enfermagem servidor público (8+ anos, HUCF/SUS), graduando recém-ingresso em ADS, avaliador de IA (Outlier/OneForma) e aluno DIO/Itaú (Inglês A2 em curso remoto) — projetei, dirigi e auditei este sistema.'}</p>
              </div>
              <span class="badge badge-cyan mono">2026-11-28 → v4.0.1</span>
            </div>
            <div class="ws-kpi-grid" style="margin-bottom:14px;">
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">${isEn ? 'Project Origin' : 'Início Real'}</p><p class="kpi-num mono" style="font-size:17px;">28/11 → 03/12</p><p class="muted">${isEn ? 'Smartphone draft -> Desktop -> 26+ commits' : 'Celular (28/11) -> PC (03/12) -> GitHub'}</p></div>
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">DIO + Itaú Java+IA</p><p class="kpi-num mono">22%</p><p class="muted">${isEn ? '6/27 activities · Module 1 (8h) + Python/Trello lab' : '6/27 ativ. · Mód. 1 (8h) + Lab Python/Trello'}</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Deterministic Proof' : 'Prova Determinística'}</p><p class="kpi-num mono">SQL == Python</p><p class="muted">${isEn ? '0% LLM numbers · 63 pytest · SHA-256' : '0% números de LLM · 63 testes · SHA-256'}</p></div>
              <div class="kpi-tile accent-amber"><p class="kpi-lbl">${isEn ? 'English Level' : 'Idioma Inglês'}</p><p class="kpi-num mono" style="font-size:17px;">A2 (In Progress)</p><p class="muted">${isEn ? 'Remote course · Targeting global & BR firms' : 'Curso remoto A2 · Empresas globais/BR'}</p></div>
            </div>
            <div class="callout info">
              <p class="callout-title">${isEn ? 'Honest First-Person Principle (Human-in-the-Loop)' : 'Princípio de Transparência em 1ª Pessoa (Human-in-the-Loop)'}</p>
              <p style="margin:0; font-size:13px; line-height:1.55;">
                ${isEn
                  ? 'As an early-stage ADS student, I did not memorize or hand-type 15,000+ lines of code alone. Applying the evaluation rigor from Outlier AI and OneForma, I directed an AI coding agent via structured prompts while keeping 100% human ownership over public-health domain rules, clinical plausibility catches (like the <1y F328 record), architectural guardrails, and deterministic verification (Pytest + SQLite).'
                  : 'Como estudante recém-ingresso em ADS, não escrevi mais de 15 mil linhas sozinho de memória. Aplicando o rigor de avaliação que pratico na Outlier AI e OneForma, dirigi o agente de IA via engenharia de prompt mantendo 100% do domínio clínico do SUS, auditorias humanas (como a detecção da AIH <1a com F328), governança e validação determinística (Pytest + SQLite).'}
              </p>
            </div>
          </div>

          <div class="q-card">
            <h3>${isEn ? 'Seven Auditable Turning Points (Git-Verified)' : 'Sete Marcos Decisórios de Virada (Auditáveis no Git)'}</h3>
            <div style="display:flex; flex-direction:column; gap:8px; margin-top:10px;">
              ${milestones.map(([dt, tt, desc]) => `
                <div class="subcard" style="padding:10px 12px;">
                  <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; margin-bottom:4px;">
                    <strong>${esc(tt)}</strong>
                    <span class="badge badge-muted mono">${esc(dt)}</span>
                  </div>
                  <p class="muted" style="margin:0; color:var(--text); font-size:12.5px;">${esc(desc)}</p>
                </div>
              `).join('')}
            </div>
          </div>

          <div class="q-card">
            <h3>${isEn ? 'Verified Certifications & Full Markdown Documents' : 'Certificações Verificadas & Documentos Completos'}</h3>
            <p class="muted">${isEn ? '7 DIO certificates (AI Foundations, Prompt Engineering, DIO Agent, Module 1 — 8h), Fiocruz Mental Health (xtYnZWyVqN), Outlier AI (Aether Generalist), and OneForma Project Echo (93.52% / 93.33%).' : '7 certificados DIO (IA Moderna, Engenharia de Prompt, DIO Agent, Módulo 1 — 8h), Fiocruz Saúde Mental (xtYnZWyVqN), Outlier AI (Aether Generalist) e OneForma Project Echo (93,52% / 93,33%).'}</p>
            <div class="btn-row" style="margin-top:10px;">
              <a class="btn-primary" style="text-decoration:none; padding:7px 12px; border-radius:8px;" href="${repoBlob}/docs/BUILD_JOURNAL.md" target="_blank" rel="noopener noreferrer">${isEn ? 'Read docs/BUILD_JOURNAL.md (1st Person) ↗' : 'Ler docs/BUILD_JOURNAL.md (1ª Pessoa) ↗'}</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/docs/AI_DISCLOSURE_AND_PROVENANCE.md" target="_blank" rel="noopener noreferrer">${isEn ? 'Read ICMJE/CRediT Journal Statement ↗' : 'Declaração Científica ICMJE/CRediT ↗'}</a>
            </div>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'harness-overview' || key === 'etl-pipeline' || key === 'error-reports' || key === 'processing-snapshots' || key === 'execution-logs') {
      const rec = m.hasHistorical ? m.histRec : (m.reconciliationAnnual || {});
      const rawN = Number(rec.raw_rows || m.annualRaw || 0);
      const mocN = Number(rec.after_munic_res || m.annualMoc || 0);
      const accN = Number(rec.final_validated || m.annualAccepted || 0);
      const capVN = m.hasHistorical
        ? Number(((m.histEpidemio || {}).chapter_v_by_age || {}).total_chapter_v_primary_aihs || 0)
        : m.annualCapV;
      const scopeTag = m.hasHistorical ? `2015–2025 (${m.histMonthsValidated}/${m.histMonthsExpected}m)` : `${m.annualUf} ${m.annualYear} (${m.monthsValidated}/12)`;
      const lines = [
        { cls: 'term-info', txt: `[1/6] DATASUS FTP verified: ${m.annualUf} ${scopeTag}` },
        { cls: 'term-ok', txt: `[2/6] SHA-256 & pyreaddbc verified across ${m.hasHistorical ? m.histMonthsValidated : 12} DBCs · latest: ${m.latestSha256.slice(0, 16)}...` },
        { cls: 'term-info', txt: `[3/6] Stage 1 Geography (MUNIC_RES=314330): ${rawN.toLocaleString()} -> ${mocN.toLocaleString()} MOC` },
        { cls: 'term-ok', txt: `[4/6] Stage 2 Pediatric Age (0–17 COD_IDADE): ${mocN.toLocaleString()} -> ${accN.toLocaleString()} accepted` },
        { cls: 'term-ok', txt: `[5/6] Stage 3–4 Dates, SQL & Cap. V: 0 invalid dates · ${capVN.toLocaleString()} Cap. V · balanced=${Boolean(rec.reconciliation_balanced)}` },
        { cls: 'term-lock', txt: `[6/6] Static GitHub Pages never executes Python · Mode 3 CLI enforces explicit confirmation` }
      ].slice(0, guidedHarnessStep);

      const funnel = [
        { lbl: isEn ? `Stage 0 · Raw MG Input (${scopeTag})` : `Etapa 0 · Bruto MG (${scopeTag})`, val: rawN, pct: 100, cls: 'bar-indigo' },
        { lbl: isEn ? 'Stage 1 · MOC Residence (314330)' : 'Etapa 1 · Residentes MOC', val: mocN, pct: Math.max(4, Math.round((mocN / Math.max(1, rawN)) * 100)), cls: 'bar-cyan' },
        { lbl: isEn ? 'Stage 2 · Ages 0–17 Accepted' : 'Etapa 2 · Faixa 0–17 Aceita', val: accN, pct: Math.max(3, Math.round((accN / Math.max(1, rawN)) * 100)), cls: 'bar-emerald' },
        { lbl: isEn ? 'Stage 3–4 · Principal Cap. V' : 'Etapa 3–4 · Cap. V Principal', val: capVN, pct: 2, cls: 'bar-violet' }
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
    const whFallback = m.warehouseSummary || {};
    mountEl.innerHTML = `
      <div class="q-card glow">
        <p class="q-eyebrow">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].catEn : global.WS_ROUTE_INDEX[routeId].catPt)}</p>
        <h2 style="margin-bottom:8px;">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].en : global.WS_ROUTE_INDEX[routeId].pt)}</h2>
        <p class="muted" style="color:var(--text); margin-bottom:14px;">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].descEn : global.WS_ROUTE_INDEX[routeId].descPt)}</p>
        <div class="ws-kpi-grid" style="margin-bottom:14px;">
          <div class="kpi-tile accent-cyan"><p class="kpi-lbl">SHA-256</p><p class="kpi-num">75+</p><p class="muted">${isEn ? 'Tracked artifacts in manifest' : 'Artefatos no manifesto'}</p></div>
          <div class="kpi-tile accent-emerald"><p class="kpi-lbl">Pytest QA</p><p class="kpi-num mono">${(global.PROJECT_PROFILE_CONFIG || {}).automatedTestCount || 63}</p><p class="muted">${isEn ? 'Passing automated checks' : 'Checagens automatizadas'}</p></div>
          <div class="kpi-tile accent-indigo"><p class="kpi-lbl">SQL Star Schema</p><p class="kpi-num" style="font-size:16px;">${whFallback.sql_vs_python_reconciled ? 'SQL == Python' : 'Implemented'}</p><p class="muted">SQLite + bi/ DAX &amp; Power Query M</p></div>
          <div class="kpi-tile accent-teal"><p class="kpi-lbl">Mode 3 · 2015–2025</p><p class="kpi-num" style="font-size:16px;">${m.covComplete ? '132/132 VALID' : (m.mode3Locked ? 'LOCKED' : 'CLI GATED')}</p><p class="muted">YAML + CLI confirmation gate</p></div>
        </div>
        <div class="btn-row">
          <button type="button" class="btn-primary" data-ws-route="docs/readme">${isEn ? 'Complete README' : 'README Completo'}</button>
          <button type="button" data-ws-route="engineering/sql">${isEn ? 'SQL Star Schema & Power BI' : 'SQL Star Schema & Power BI'}</button>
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

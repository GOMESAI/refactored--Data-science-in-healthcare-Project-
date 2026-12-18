/* ==========================================================================
   International Health & Pathology SVG Symbols + Verified Niche Metadata
   CSP-safe inline SVG (zero external URLs/GIFs), Dark/Light adaptive, Apache-2.0
   Respects prefers-reduced-motion: reduce via CSS keyframes in workspace.css
   ========================================================================== */
(function (global) {
  'use strict';

  function svgWrap(inner, size, cls, label) {
    const px = Number(size) || 40;
    const extraCls = cls ? ` ${cls}` : '';
    const safeLabel = String(label || 'icon').replace(/"/g, '&quot;');
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="${px}" height="${px}" class="niche-svg${extraCls}" role="img" aria-label="${safeLabel}" fill="none" stroke-linecap="round" stroke-linejoin="round">${inner}</svg>`;
  }

  const NICHE_ICONS = {
    mentalHealth(size, cls) {
      return svgWrap(
        `<circle cx="24" cy="24" r="20" stroke="currentColor" stroke-opacity="0.18" stroke-width="1.5"/>` +
        `<path d="M23 13c-4.5 0-8 3-8 7.2 0 1.4.4 2.7 1.1 3.8-1.4 1.3-2.1 3.1-1.8 5 .5 3 3.1 5.2 6.2 5.2H23V13z" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M25 13c4.5 0 8 3 8 7.2 0 1.4-.4 2.7-1.1 3.8 1.4 1.3 2.1 3.1 1.8 5-.5 3-3.1 5.2-6.2 5.2H25V13z" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M18.5 22c2 0 2.5-2.5 4-2.5s2 5 3.5 5 2-2.5 3.5-2.5" stroke="currentColor" stroke-width="1.8" class="ico-pulse-stroke"/>` +
        `<circle cx="19" cy="18.5" r="1.8" fill="currentColor" class="ico-pulse-node"/>` +
        `<circle cx="29" cy="28.5" r="1.8" fill="currentColor" class="ico-pulse-node delay-1"/>` +
        `<circle cx="29" cy="18" r="1.4" fill="currentColor" class="ico-pulse-node delay-2"/>`,
        size, cls, 'Mental Health ICD-10 Chapter V'
      );
    },

    scorpionism(size, cls) {
      return svgWrap(
        `<path d="M24 5L42 37H6L24 5z" stroke="currentColor" stroke-opacity="0.24" stroke-width="1.5" class="ico-amber-sweep"/>` +
        `<path d="M24 33c0-4 2-7 4-9 2.5-2.5 4.5-6 3.5-9.5-.8-2.6-3-3.8-5.2-2.5" stroke="currentColor" stroke-width="2.1"/>` +
        `<circle cx="25.8" cy="12" r="1.5" fill="currentColor" class="ico-pulse-node"/>` +
        `<ellipse cx="23.5" cy="29.5" rx="4.2" ry="6.2" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M19.5 27.5l-4.5-2-2.5-3.2M27.5 27.5l4.5-2 2.2-2.8" stroke="currentColor" stroke-width="1.8"/>` +
        `<path d="M19.3 31l-4.8 1.5M19.7 33.8l-3.8 3M27.7 31l4.8 1.5M27.3 33.8l3.8 3" stroke="currentColor" stroke-width="1.6"/>` +
        `<path d="M13 21.5c-.6-1.5.4-2.8 1.7-2.2M34 21.8c.7-1.4-.2-2.8-1.6-2.2" stroke="currentColor" stroke-width="1.7"/>`,
        size, cls, 'Scorpionism ICD-10 T63.2 and X22'
      );
    },

    covid19(size, cls) {
      return svgWrap(
        `<g class="ico-slow-spin">` +
          `<circle cx="24" cy="24" r="10.5" stroke="currentColor" stroke-width="2"/>` +
          `<path d="M24 13.5V8M24 40v-5.5M13.5 24H8M40 24h-5.5" stroke="currentColor" stroke-width="2"/>` +
          `<path d="M16.6 16.6l-3.8-3.8M35.2 35.2l-3.8-3.8M31.4 16.6l3.8-3.8M12.8 35.2l3.8-3.8" stroke="currentColor" stroke-width="1.8"/>` +
          `<circle cx="24" cy="7.5" r="2" fill="currentColor"/><circle cx="24" cy="40.5" r="2" fill="currentColor"/>` +
          `<circle cx="7.5" cy="24" r="2" fill="currentColor"/><circle cx="40.5" cy="24" r="2" fill="currentColor"/>` +
          `<circle cx="12.3" cy="12.3" r="1.6" fill="currentColor"/><circle cx="35.7" cy="35.7" r="1.6" fill="currentColor"/>` +
          `<circle cx="35.7" cy="12.3" r="1.6" fill="currentColor"/><circle cx="12.3" cy="35.7" r="1.6" fill="currentColor"/>` +
        `</g>` +
        `<circle cx="20.5" cy="21.5" r="1.8" fill="currentColor" fill-opacity="0.7" class="ico-pulse-node"/>` +
        `<circle cx="27" cy="26.5" r="2.2" fill="currentColor" fill-opacity="0.55" class="ico-pulse-node delay-1"/>`,
        size, cls, 'COVID-19 ICD-10 B34.2 and U07.1'
      );
    },

    shieldPediatric(size, cls) {
      return svgWrap(
        `<path d="M24 6l14 5.5v11.5c0 9.2-5.9 16.8-14 19.5C15.9 39.8 10 32.2 10 23V11.5L24 6z" stroke="currentColor" stroke-width="2" class="ico-shield-glow"/>` +
        `<path d="M18 24.5l4 4 8.5-9" stroke="currentColor" stroke-width="2.4"/>`,
        size, cls, 'Pediatric 0-17 Privacy Shield'
      );
    },

    bronzeRepo(size, cls) {
      return svgWrap(
        `<path d="M24 8l15 7.5L24 23 9 15.5 24 8z" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M9 24l15 7.5L39 24" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M9 32.5L24 40l15-7.5" stroke="currentColor" stroke-width="2" stroke-opacity="0.65"/>`,
        size, cls, 'Shared Neutral Bronze Repository'
      );
    },

    menuGate(size, cls) {
      return svgWrap(
        `<circle cx="11" cy="24" r="3.5" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M14.5 24H23l6-11h6M23 24h12M23 24l6 11h6" stroke="currentColor" stroke-width="2"/>` +
        `<circle cx="38" cy="13" r="3" fill="currentColor" class="ico-pulse-node"/>` +
        `<circle cx="38" cy="24" r="3" fill="currentColor" class="ico-pulse-node delay-1"/>` +
        `<circle cx="38" cy="35" r="3" fill="currentColor" class="ico-pulse-node delay-2"/>`,
        size, cls, 'Menu Especial Multi-Study Gate'
      );
    },

    statusOk(size) {
      return svgWrap(`<circle cx="24" cy="24" r="17" stroke="currentColor" stroke-width="2.4"/><path d="M16 24.5l5.5 5.5 11-12" stroke="currentColor" stroke-width="2.8"/>`, size || 18, 'ico-inline', 'Compatible');
    },
    statusWarn(size) {
      return svgWrap(`<path d="M24 8L42 39H6L24 8z" stroke="currentColor" stroke-width="2.4"/><path d="M24 19v10" stroke="currentColor" stroke-width="2.8"/><circle cx="24" cy="33.5" r="1.8" fill="currentColor"/>`, size || 18, 'ico-inline', 'Review required');
    },
    statusAlert(size) {
      return svgWrap(`<circle cx="24" cy="24" r="17" stroke="currentColor" stroke-width="2.4"/><path d="M25.5 12L17 26h7l-1.5 10L31 22h-7l1.5-10z" stroke="currentColor" stroke-width="2.2"/>`, size || 18, 'ico-inline', 'Probable inconsistency');
    }
  };

  /* Authoritative verified data for Studies B and C (from RDMG_2024_2024_pediatric_bronze.parquet, 12 DBCs MG).
     Study A reads live metrics dynamically from getSharedVerifiedMetrics(snap). */
  const PEDIATRIC_NICHES_DATA = {
    study_b_scorpionism: {
      studyId: 'study_b_scorpionism',
      routeId: 'research/niche-scorpionism',
      iconKey: 'scorpionism',
      accentClass: 'niche-amber',
      icdPill: 'T63.2 · X22',
      scopeEn: 'Minas Gerais (statewide) · Ages 0–17 strictly',
      scopePt: 'Minas Gerais (estadual) · 0–17 anos estrito',
      sourceLabel: 'data/raw/sihsus/ · 12 DBCs (2024)',
      denominatorAihs: 205540,
      rawRowsScanned: 1558079,
      rejectedAdults: 1352539,
      primaryAihs: 416,
      secondaryX22: 248,
      pairedT632X22: 223,
      meanLosDays: 1.88,
      deathsPublicDisplay: '<5',
      deathsSuppressed: true,
      ageRows: [
        { stratumEn: '< 1 year', stratumPt: 'Menores de 1 ano', count: 21, display: '21', suppressed: false },
        { stratumEn: '1 to 4 years', stratumPt: '1 a 4 anos', count: 221, display: '221', suppressed: false },
        { stratumEn: '5 to 9 years', stratumPt: '5 a 9 anos', count: 122, display: '122', suppressed: false },
        { stratumEn: '10 to 14 years', stratumPt: '10 a 14 anos', count: 43, display: '43', suppressed: false },
        { stratumEn: '15 to 17 years', stratumPt: '15 a 17 anos', count: 9, display: '9', suppressed: false }
      ],
      cliCmd: 'python -m acquisition.cli bronze-ingest --scope historical --uf MG --start-year 2015 --end-year 2025\npython -m acquisition.cli gate-review --bronze data/bronze/RDMG_2015_2025_pediatric_bronze.parquet --study study_b_scorpionism --action REVIEW_AND_PROCEED'
    },
    study_c_covid19: {
      studyId: 'study_c_covid19',
      routeId: 'research/niche-covid19',
      iconKey: 'covid19',
      accentClass: 'niche-emerald',
      icdPill: 'B34.2 · U07.1/U07.2',
      scopeEn: 'Minas Gerais (statewide) · Ages 0–17 strictly',
      scopePt: 'Minas Gerais (estadual) · 0–17 anos estrito',
      sourceLabel: 'data/raw/sihsus/ · 12 DBCs (2024)',
      denominatorAihs: 205540,
      rawRowsScanned: 1558079,
      rejectedAdults: 1352539,
      b342Primary: 123,
      b342Secondary: 27,
      u071u072Count: 0,
      unionTotal: 150,
      ageRows: [
        { stratumEn: '< 1 year', stratumPt: 'Menores de 1 ano', count: 97, display: '97', suppressed: false },
        { stratumEn: '1 to 4 years', stratumPt: '1 a 4 anos', count: 27, display: '27', suppressed: false },
        { stratumEn: '5 to 9 years', stratumPt: '5 a 9 anos', count: 10, display: '10', suppressed: false },
        { stratumEn: '10 to 14 years', stratumPt: '10 a 14 anos', count: 9, display: '9', suppressed: false },
        { stratumEn: '15 to 17 years', stratumPt: '15 a 17 anos', count: 7, display: '7', suppressed: false }
      ],
      cliCmd: 'python -m acquisition.cli bronze-ingest --scope historical --uf MG --start-year 2015 --end-year 2025\npython -m acquisition.cli gate-review --bronze data/bronze/RDMG_2015_2025_pediatric_bronze.parquet --study study_c_covid19 --action REVIEW_AND_PROCEED'
    }
  };

  global.NICHE_ICONS = NICHE_ICONS;
  global.PEDIATRIC_NICHES_DATA = PEDIATRIC_NICHES_DATA;
})(window);

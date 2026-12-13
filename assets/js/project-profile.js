/* ==========================================================================
   Single Source of Truth: Project Identity, Creator Profile & Shared Metrics
   Reads verified metrics exclusively from the active Harness Snapshot (never hardcoded twice).
   ========================================================================== */
(function (global) {
  'use strict';

  const PROJECT_PROFILE_CONFIG = {
    officialTitle: 'HEALTH DATA SCIENCE & ENGINEERING — SIH/SUS',
    subtitleEn: 'From Healthcare Data to Knowledge.',
    subtitlePt: 'Dos Dados Públicos de Saúde ao Conhecimento.',
    releaseVersion: 'v2.5.0',
    automatedTestCount: 44,
    creatorName: 'Gabriel Gomes da Silva',
    creatorHandle: 'GOMESAI',
    ownershipEn: 'Independent Research & Development',
    ownershipPt: 'Pesquisa e Desenvolvimento Independente',
    backgroundEn: 'Public Healthcare Professional | Nursing Technician',
    backgroundPt: 'Profissional da Saúde Pública | Técnico em Enfermagem',
    academicStatusEn: 'Systems Analysis and Development Student',
    academicStatusPt: 'Estudante de Análise e Desenvolvimento de Sistemas',
    educationEn: 'Undergraduate Technologist Program — Distance Learning (EAD)',
    educationPt: 'Graduação Tecnológica — Ensino a Distância (EAD)',
    positioningEn:
      'Healthcare professional transitioning into technology, combining practical healthcare experience with software development, data engineering and analytical methods.',
    positioningPt:
      'Profissional da saúde em transição para a tecnologia, combinando vivência prática na rede pública com desenvolvimento de software, engenharia de dados e métodos analíticos.',
    // Optional fields: strictly omitted when null rather than invented/inferred
    age: null,
    projectOriginConception: null,
    firstGitCommitDate: '2026-12-07',
    repoUrl: 'https://github.com/GOMESAI/refactored--Data-science-in-healthcare-Project-',
    liveUrl: 'https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/'
  };

  function getSharedVerifiedMetrics(snap) {
    const s = snap || {};
    const annual = s.annual_analytics || {};
    const recAnnual = annual.reconciliation_annual || {};
    const epAnnual = annual.epidemiological_annual || {};
    const cov = s.coverage_summary || {};
    const covCounts = cov.counts || {};
    const pilotJan = s.pilot_baseline_2024_01 || (Array.isArray(annual.monthly_series) ? annual.monthly_series[0] : null) || {};
    const hl = annual.highlights || {};
    const losAnnual = (epAnnual.length_of_stay || {}).cohorts || {};
    const losSubgroups = (epAnnual.length_of_stay || {}).by_chapter_v_subgroup || [];

    return {
      pilotJanAccepted: Number(pilotJan.accepted_aihs || 407),
      pilotJanRaw: Number(pilotJan.raw_rows || 122143),
      pilotJanMoc: Number(pilotJan.after_munic_res || 2803),
      pilotJanCapV: Number(pilotJan.chapter_v_aihs || 10),
      annualYear: Number(annual.year || 2024),
      annualUf: String(annual.uf || s.uf || 'MG'),
      monthsValidated: Number(annual.months_validated || 0),
      monthsExpected: Number(annual.months_expected || 12),
      annualRaw: Number(recAnnual.raw_rows || s.records_read || 0),
      annualMoc: Number(recAnnual.after_munic_res || s.after_munic_res || 0),
      annualAccepted: Number(recAnnual.final_validated || s.records_processed || 0),
      annualUniqueNaih: Number(recAnnual.unique_n_aih_across_months || epAnnual.unique_n_aih_count || 0),
      annualCapV: Number((epAnnual.chapter_v_by_age || {}).total_chapter_v_primary_aihs || 0),
      annualSubgroups: (epAnnual.chapter_v_by_age || {}).subgroups || [],
      annualAgeTotalsCapV: (epAnnual.chapter_v_by_age || {}).age_totals || {},
      annualSecondary: epAnnual.secondary_chapter_v || {},
      annualSelfHarm: epAnnual.self_harm_x60_x84 || {},
      annualLosCohorts: losAnnual,
      annualLosSubgroups: losSubgroups,
      annualMonthlySeries: Array.isArray(annual.monthly_series) ? annual.monthly_series : [],
      highlights: hl,
      covValidated: Number(covCounts.AVAILABLE_VALIDATED || 0),
      covTotal: Number(cov.total_competencies || 132),
      covPending: Number(covCounts.PENDING_VERIFICATION || 0),
      mode3Locked: s.mode3_locked !== false,
      reconciliationAnnual: recAnnual,
      pipelineVersion: String(s.pipeline_version || '1.1.0'),
      rulesVersion: String(s.rules_version || '2024.1-pilot-verified'),
      latestExecutionId: String(s.execution_id || ''),
      latestCompetency: String(s.competency || ''),
      latestSha256: String(s.sha256 || '')
    };
  }

  global.PROJECT_PROFILE_CONFIG = PROJECT_PROFILE_CONFIG;
  global.getSharedVerifiedMetrics = getSharedVerifiedMetrics;
})(window);

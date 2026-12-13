// ============================================================================
// Power Query (M) — SIH/SUS Star Schema Loader for Power BI Desktop
// Usage: Create a Text parameter named `pWarehouseFolder` pointing to:
//   <repo-root>\data\warehouse\powerbi_export
// Uses Culture="en-US" to avoid decimal dot/comma parsing errors on PT-BR Windows.
// ============================================================================

let
    LoadTable = (fileName as text) as table =>
        let
            FullPath = Text.TrimEnd(pWarehouseFolder, "\") & "\" & fileName & ".csv",
            RawCsv = Csv.Document(
                File.Contents(FullPath),
                [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
            ),
            Promoted = Table.PromoteHeaders(RawCsv, [PromoteAllScalars=true])
        in
            Promoted,

    dim_calendar = Table.TransformColumnTypes(
        LoadTable("dim_calendar"),
        {{"competency", type text}, {"year", Int64.Type}, {"month", Int64.Type}, {"quarter_label", type text}, {"semester_label", type text}, {"pandemic_phase", type text}, {"coverage_status", type text}},
        "en-US"
    ),

    dim_age_stratum = Table.TransformColumnTypes(
        LoadTable("dim_age_stratum"),
        {{"stratum_id", Int64.Type}, {"stratum_en", type text}, {"stratum_pt", type text}, {"display_order", Int64.Type}},
        "en-US"
    ),

    dim_icd10_group = Table.TransformColumnTypes(
        LoadTable("dim_icd10_group"),
        {{"group_id", type text}, {"group_name_en", type text}, {"group_name_pt", type text}, {"methodological_note", type text}},
        "en-US"
    ),

    dim_aih_type = Table.TransformColumnTypes(
        LoadTable("dim_aih_type"),
        {{"ident_code", type text}, {"description_en", type text}, {"description_pt", type text}},
        "en-US"
    ),

    dim_clinical_plausibility = Table.TransformColumnTypes(
        LoadTable("dim_clinical_plausibility"),
        {{"plausibility_flag", type text}, {"severity", type text}, {"description_en", type text}, {"description_pt", type text}},
        "en-US"
    ),

    fact_aih_admissions = Table.TransformColumnTypes(
        LoadTable("fact_aih_admissions"),
        {
            {"record_pk", type text}, {"aih_hash_id", type text}, {"competency", type text},
            {"year", Int64.Type}, {"month", Int64.Type}, {"quarter_label", type text},
            {"munic_res", type text}, {"munic_mov", type text}, {"in_municipality_care", Int64.Type},
            {"diag_princ", type text}, {"diag_princ_cat3", type text}, {"icd10_group_id", type text},
            {"is_chapter_v_primary", Int64.Type}, {"is_depressive_f32_f33", Int64.Type},
            {"sex_code", type text}, {"sex_label", type text}, {"cod_idade", type text},
            {"idade_anos", type number}, {"age_stratum_id", Int64.Type},
            {"dt_inter", type date}, {"dt_saida", type date}, {"admission_year", Int64.Type},
            {"dias_perm", Int64.Type}, {"los_bucket", type text}, {"val_tot", type number},
            {"ident_code", type text}, {"care_urgency_code", type text}, {"ward_specialty_code", type text},
            {"cnes_code", type text}, {"mortality_flag", Int64.Type},
            {"plausibility_flag", type text}, {"plausibility_rule_id", type text},
            {"has_any_secondary", Int64.Type}, {"has_secondary_cap_v", Int64.Type},
            {"has_x60_x84", Int64.Type}, {"has_y10_y34", Int64.Type}, {"is_drug_poisoning_t36_t50", Int64.Type}
        },
        "en-US"
    ),

    fact_secondary_diagnoses = Table.TransformColumnTypes(
        LoadTable("fact_secondary_diagnoses"),
        {
            {"sec_id", Int64.Type}, {"record_pk", type text}, {"aih_hash_id", type text},
            {"competency", type text}, {"diag_position", type text}, {"icd10_code", type text},
            {"tpdisec_code", type text}, {"is_chapter_v", Int64.Type},
            {"is_x60_x84", Int64.Type}, {"is_y10_y34", Int64.Type}, {"external_cause_group", type text}
        },
        "en-US"
    )
in
    fact_aih_admissions

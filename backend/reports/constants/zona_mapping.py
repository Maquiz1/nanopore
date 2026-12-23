# reports/constants.py
ZONAL_DQ_FIELD_MAPPING = {
# 1(a)-(c) sample received? (nanopore/sample_receipt.py)
    "missing_sputum_received": ["sputum_received"],
    "missing_sputum_not_received_reason": ["sputum_not_received_reason"],
    "missing_sputum_not_received_other": ["sputum_not_received_other"],
# Basic fields
    "missing_date_sputum_received": ["date_sputum_received"],
    "missing_unique_lab_no": ["unique_lab_no"],
    "duplicate_unique_lab_no": ["unique_lab_no"],
    "missing_sample_volume": ["sample_volume"],
    "missing_appearance": ["appearance"],

    # Culture
    "missing_culture_performed": ["culture_performed"],
    "missing_culture_method": ["culture_method"],
    "missing_microscopy_type": ["microscopy_type"],
    "missing_microscopy_date": ["microscopy_date"],
    "missing_microscopy_results": ["microscopy_results"],

    # LJ culture
    "missing_lj_inoculation_date": ["lj_inoculation_date"],
    "missing_lj_results_date": ["lj_results_date"],
    "missing_lj_results": ["lj_results"],

    # MGIT culture
    "missing_mgit_inoculation_date": ["mgit_inoculation_date"],
    "missing_mgit_results_date": ["mgit_results_date"],
    "missing_mgit_results": ["mgit_results"],

    # Culture isolate
    "missing_culture_isolate":["culture_isolate"],
    "missing_isolate_date": ["isolate_date"],
    "missing_isolate_unique_lab_no": ["isolate_unique_lab_no"],
    "isolate_no_not_submitted": ["isolate_unique_lab_no"],

    # Phenotypic DST
    "missing_phenotypic_performed": ["phenotypic_performed"],
    
    # First line Phenotypic DST
    "missing_first_line_dst_performed": ["first_line_dst_performed"],
    "missing_first_line_dst_performed_date": ["first_line_dst_performed_date"],
    "missing_first_line_dst_results_date": ["first_line_dst_results_date"],
    "missing_first_line_dst_results": ["rifampicin", "isoniazid", "ethambutol"],
    
    # Second line Phenotypic DST
    "missing_second_line_dst_performed": ["second_line_dst_performed"],
    "missing_second_line_dst_performed_date": ["second_line_dst_performed_date"],
    "missing_second_line_dst_results_date": ["second_line_dst_results_date"],
    "missing_second_line_dst_results": [
        "levofloxacin", "bedaquiline", "linezolid", "clofazimine", 
        "cycloserine", "delamanid", "pretomanid"
    ],

    # Xpert XDR
    "missing_xpert_xdr_performed": ["xpert_xdr_performed"],
    "missing_xpert_xdr_date_performed": ["xpert_xdr_date_performed"],
    "missing_xpert_xdr_results": [
        "xpert_xdr_isoniazid",
        "xpert_xdr_fluoroquinolones",
        "xpert_xdr_amikacin",
        "xpert_xdr_kanamycin",
        "xpert_xdr_capreomycin",
        "xpert_xdr_ethionamide"
    ],
    
    # LPA
    "missing_lpa": ["lpa"],
    
    # First line LPA
    "missing_first_line_lpa": ["first_line_lpa"],
    "missing_first_line_lpa_date": ["first_line_lpa_date"],
    "missing_first_line_drugs": ["first_line_drugs"],
    "missing_lpa1_mtb": ["lpa1_mtb"],
    "missing_lpa1_rif": ["lpa1_rif"],
    "missing_lpa1_inh": ["lpa1_inh"],

    # Second line LPA
    "missing_second_line_lpa": ["second_line_lpa"],
    "missing_second_line_lpa_date": ["second_line_lpa_date"],
    "missing_second_line_drugs": ["second_line_drugs"],
    "missing_lpa2_mtb": ["lpa2_mtb"],
    "missing_lpa2_rfluoroquinolones": ["lpa2_rfluoroquinolones"],
    "missing_lpa2_aminoglycosides": ["lpa2_aminoglycosides"],
    "missing_lpa2_kanamycin": ["lpa2_kanamycin"],

    # Nanopore
    "missing_nanopore_done": ["nanopore_done"],
    "missing_nanopore_sequencing_date": ["nanopore_sequencing_date"],
    "missing_nanopore_results": ["nanopore_results"],
    
    # EPI to ME
    "missing_epi_to_me": ["epi_to_me"],
    "missing_epi_to_me_date": ["epi_to_me_date"],
    "missing_epi_to_me_version": ["epi_to_me_version"],
    "missing_sequencing_results": ["sequencing_results"],

    # DELAYED SEQUENCING
    "missing_sequencing_delayed": ["sequencing_delayed"],
    "missing_sequencing_delayed_days": ["sequencing_delayed_days"],
    "missing_sequencing_delayed_reasons": ["sequencing_delayed_reasons"],
    "missing_sequencing_delayed_others": ["sequencing_delayed_others"],
    
    # NANOPRE DRUG RESULTS
    "missing_nanopore_drug_results": [
        "nano_amikacin","nano_bedaquiline","nano_capreomycin","nano_clofazimine",
        "nano_delamanid","nano_ethambutol","nano_ethionamide","nano_isoniazid",
        "nano_kanamycin","nano_levofloxacin","nano_linezolid","nano_moxifloxacin",
        "nano_pretomanid","nano_pyrazinamide","nano_rifampicin","nano_streptomycin"
    ],
}

# A positive culture (Dar es Salaam) or an isolate sent to CTRL (other zones) whose DST isn't
# done yet: listed for information (CTRL work, CTRL isolates), never a query (data dictionary D05/D06).
WAITING_FOR_DST = "missing_phenotypic_performed"

# Queries CTRL answers for other zones (reports/services/zonal_dq/ctrl.py), with the page's labels.
CTRL_QUERIES = {
    "missing_isolate_unique_lab_no": "Isolate lab number",
    "missing_first_line_dst_performed": "First-line DST performed",
    "missing_first_line_dst_performed_date": "First-line date performed",
    "missing_first_line_dst_results_date": "First-line results date",
    "missing_first_line_dst_results": "First-line results",
    "missing_second_line_dst_performed": "Second-line DST performed",
    "missing_second_line_dst_performed_date": "Second-line date performed",
    "missing_second_line_dst_results_date": "Second-line results date",
    "missing_second_line_dst_results": "Second-line results",
}

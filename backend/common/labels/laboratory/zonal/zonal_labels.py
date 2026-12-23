ZONAL_LABELS = {
    "screening":"PID",
    
    # Specimen Receipt
    "sputum_received": "1(a). Sputum sample received in the laboratory?",
    "sputum_not_received_reason": "1(b). Why was the sample not received?",
    "sputum_not_received_other": "1(c). Other reason, specify",

    "date_sputum_received":"2. Date sputum sample received in laboratory",
    "appearance":"3. Appearance",
    "sample_volume":"4. Approximate volume",
    "unique_lab_no":"5. Unique laboratory number assigned to sample",
    
    # Culture
    
    "culture_performed":"6(a). Was culture performed?",
    "culture_method":"6(b). Culture Method ?",
    "microscopy_type":"7(a). Type Microscopy conducted ?",
    "microscopy_date":"7(b). Date Microscopy conducted",
    "microscopy_results":"7(c). Microscopy results",
    
    # LJ Results
    "lj_inoculation_date":"8. LJ Date of culture inoculation",
    "lj_results_date":"9. LJ Date of culture results",
    "lj_results":"10. LJ Culture result",
    
    # MGIT Results
    "mgit_inoculation_date":"8. MGIT Date of culture inoculation",
    "mgit_results_date":"9. MGIT Date of culture results",
    "mgit_results":"10. MGIT Culture result",
    
    # Culture Isolate
    "culture_isolate":"11. Was the culture isolate submitted to CTRL for phenotypic DST testing?",
    "isolate_date":"11(a). Isolate Date",
    "isolate_unique_lab_no":"11(b). Isolate Unique Laboratory Number",
    
    # Phenotypic DST
    "phenotypic_performed":"12a. Was phenotypic DST performed?",
    "phenotypic_date_performed":"12(b). Date of performing phenotypic DST?",
    "phenotypic_date_results":"12(c). Date of phenotypic DST Results?",
    
    "first_line_dst_performed":"12(d). Was first-line phenotypic DST performed?",
    "first_line_dst_performed_date":"12(d). Date of performing first-line DST?",
    "first_line_dst_results_date":"12(e). Date of first-line DST results?",
    
    "second_line_dst_performed":"12(d). Was second-line phenotypic DST performed?",
    "second_line_dst_performed_date":"12(f). Date of performing second-line DST?",
    "second_line_dst_results_date":"12(g). Date of second-line DST results?",
    
    # Phenotypic DST RESULTS
    "rifampicin":"13(a). Rifampicin",
    "isoniazid":"13(b). Isoniazid",
    "levofloxacin":"13(c). Levofloxacin",
    
    "moxifloxacin":"13(d). Moxifloxacin",
    "bedaquiline":"13(e). Bedaquiline",
    "linezolid":"13(f). Linezolid",
    "clofazimine":"13(g). Clofazimine",
    "cycloserine":"13(h). Cycloserine",
    "terizidone":"13(i). Terizidone",
    "ethambutol":"13(j). Ethambutol",
    
    "delamanid":"13(k). Delamanid",
    "pyrazinamide":"13(l). Pyrazinamide",
    "imipenem":"13(m). Imipenem",
    "cilastatin":"13(n). Cilastatin",
    "meropenem":"13(o). Meropenem",
    "amikacin":"13(p). Amikacin",
    "streptomycin":"13(q). Streptomycin",
    "ethionamide":"13(r). Ethionamide",
    "prothionamide":"13(s). Prothionamide",
    "para_aminosalicylic_acid":"13(t). Para-aminosalicylic acid",
    "pretomanid":"13(u). Pretomanid",
    
    # Xpert XDR
    "xpert_xdr_performed":"14(a). Was Xpert XDR performed?",
    "xpert_xdr_date_performed":"14(b). Date of performing Xpert XDR testing?",
    
    # Xpert XDR RESULTS
    "xpert_xdr_isoniazid":"15(a). Isoniazid",
    "xpert_xdr_fluoroquinolones":"15(b). Fluoroquinolones",
    "xpert_xdr_amikacin":"15(c). Amikacin",
    "xpert_xdr_kanamycin":"15(d). Kanamycin",
    "xpert_xdr_capreomycin":"15(e). Capreomycin",
    "xpert_xdr_ethionamide":"15(f). Ethionamide",
    
    "lpa":"16(a). Was LPA conducted?",
    # First-Line LPA
    "first_line_lpa":"16. Was first-line LPA conducted?",
    "first_line_lpa_date":"17(a). Date of performing first-line LPA?",
    "first_line_drugs":"17(b). Line probe assay (1st line drugs) (GenoType MTBDRplus V2)",
    "lpa1_mtb":"17(c). MTB result on LPA1",
    "lpa1_rif":"17(d). RIF result",
    "lpa1_inh":"17(e). INH result",
    
    # Second-Line LPA
    "second_line_lpa":"18. Was second-line LPA conducted?",
    "second_line_lpa_date":"19(a). Date of performing second-line LPA?",
    "second_line_drugs":"19(b). Line probe assay (2nd line drugs) (GenoType MTBDRsl V2)",
    "lpa2_mtb":"19(c). MTB result on LPA2",
    "lpa2_rfluoroquinolones":"19(d). RFluoroquinolones",
    "lpa2_aminoglycosides":"19(e). Aminoglycosides",
    "lpa2_kanamycin":"19(f). Kanamycin",
    
    # Nanopore sequencing
    "nanopore_done":"20(a). Was nanopore sequencing done for this patient?",
    "nanopore_sequencing_date":"20(b). Date of Nanopore sequencing conducted",
    "nanopore_results":"21(e). Nanopore sequencing results",
    
    # EPI to ME
    "epi_to_me":"21(a). Did you analyse your data using the EPI2ME workflow?",
    "epi_to_me_date":"21(b). EPI2ME analysis date:",
    "epi_to_me_version":"21(c). EPI2ME software version used for the analysis (free text):",
    "sequencing_results":"21(d). Were the sequencing results exported to a *.csv-file?",

    # DELAYED SEQUENCING
    "sequencing_delayed":"21(f). Was there a delay in sequencing the sample?",
    "sequencing_delayed_days":"21(g). If yes, number of days delayed:",
    "sequencing_delayed_reasons":"21(h). Reason(s) for delay in sequencing the sample:",
    "sequencing_delayed_others":"21(i). If others, please specify:",

    # Nanopore sequencing Results
    "nano_amikacin":"22(a). Amikacin(AMK)",
    "nano_bedaquiline":"22(b). Bedaquiline(BDQ)",
    "nano_capreomycin":"22(c). Capreomycin (CAP)",
    "nano_clofazimine":"22(d). Clofazimine(CFZ)",
    "nano_delamanid":"22(e). Delamanid(DLM)",
    "nano_ethambutol":"22(f). Ethambutol(EMB)",
    "nano_ethionamide":"22(g). Ethionamide(ETO)",
    "nano_isoniazid":"22(h). Isoniazid (INH)",
    "nano_kanamycin":"22(i).Kanamycin (KAN)",
    "nano_levofloxacin":"22(j). Levofloxacin(LFX)",
    "nano_linezolid":"22(k). Linezolid(LZD)",
    "nano_moxifloxacin":"22(l). Moxifloxacin(MXF)",
    "nano_pretomanid":"22(m).Pretomanid (PMD)",
    "nano_pyrazinamide":"22(n). Pyrazinamide(PZA)",
    "nano_rifampicin":"22(o). Rifampicin (RIF)",
    "nano_streptomycin":"22(p). Streptomycin(STM)",
    
    # Additional Remarks
    "remarks":"23. Any remarks on any of the tests above:"
}

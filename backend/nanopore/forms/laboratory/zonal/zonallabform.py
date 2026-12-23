from nanopore.forms.laboratory.lpa_rules import relax_lpa_lines, require_lpa_lines_when_done
from nanopore.forms.laboratory.nanopore_rules import settle_nanopore
from nanopore import sample_receipt
from nanopore.zonal_rules import CTRL_FIELDS, LAB_NUMBER_ONLY_FIELDS, ctrl_answers, is_lab_number_only
from django import forms
from nanopore.forms.reason_for_change import REASON, ReasonForChangeMixin
from django.core.exceptions import ValidationError
from nanopore.models import ZonalLaboratory
from options.models import YesNo,SampleAppearance, FirstLineDrugs, INHResultLPA, SecondLineDrugs, NanoporeSequencingResults, NanoporeSequencingDelayedReasons
from common.labels.laboratory.zonal.zonal_labels import ZONAL_LABELS   # ✅ import from core app

class ZonalLaboratoryForm(ReasonForChangeMixin, forms.ModelForm):
    class Meta:
        model = ZonalLaboratory
        fields = [
            "screening", 
            # Specimen Receipt: 1(a)-(c) first (nanopore/sample_receipt.py)
            "sputum_received", "sputum_not_received_reason", "sputum_not_received_other",
            "date_sputum_received", "appearance", "sample_volume", "unique_lab_no",
            
            # Culture
            "culture_performed", "culture_method", "microscopy_type", "microscopy_date", "microscopy_results",
            
            # LJ Results
            "lj_inoculation_date", "lj_results_date", "lj_results",
            
            # MGIT Results
            "mgit_inoculation_date", "mgit_results_date", "mgit_results",
            
            # Culture Isolate
            "culture_isolate", "isolate_date","isolate_unique_lab_no",
            
            # Phenotypic DST
            
            "phenotypic_performed", "phenotypic_date_performed", "phenotypic_date_results",
            "first_line_dst_performed","first_line_dst_performed_date", "first_line_dst_results_date",
            "second_line_dst_performed","second_line_dst_performed_date", "second_line_dst_results_date",
            
            # Phenotypic DST RESULTS
            # FIRST LINE
            "rifampicin", "isoniazid", "ethambutol",
            
            # SECOND LINE
            "levofloxacin", "bedaquiline","linezolid","clofazimine",
            "cycloserine","delamanid","pretomanid",
            
            # TO BE ADDED LETTERS
            "pyrazinamide", "imipenem", "cilastatin", "meropenem","terizidone","moxifloxacin",
            "amikacin", "streptomycin", "ethionamide", "prothionamide", "para_aminosalicylic_acid",
            
            # Xpert XDR
            "xpert_xdr_performed", "xpert_xdr_date_performed",
            
            # Xpert XDR RESULTS
            "xpert_xdr_isoniazid",
            "xpert_xdr_fluoroquinolones",
            "xpert_xdr_amikacin",
            "xpert_xdr_kanamycin",
            "xpert_xdr_capreomycin",
            "xpert_xdr_ethionamide",
                             
            "lpa",

            # First-Line LPA
            "first_line_lpa",
            "first_line_lpa_date",
            "first_line_drugs",
            "lpa1_mtb",
            "lpa1_rif",
            "lpa1_inh",

            # Second-Line LPA
            "second_line_lpa",
            "second_line_lpa_date",
            "second_line_drugs",
            "lpa2_mtb",
            "lpa2_rfluoroquinolones",
            "lpa2_aminoglycosides",
            "lpa2_kanamycin",
            
            
            # Nanopore sequencing
            "nanopore_done",
            "nanopore_sequencing_date",
            "epi_to_me",
            "epi_to_me_date",
            "epi_to_me_version",
            "sequencing_results",
            "nanopore_results",
            "sequencing_delayed",
            "sequencing_delayed_days",
            "sequencing_delayed_reasons",
            "sequencing_delayed_others",
            
            # Nanopore sequencing Results

            "nano_amikacin",
            "nano_bedaquiline",
            "nano_capreomycin",
            "nano_clofazimine",
            "nano_delamanid",
            "nano_ethambutol",
            "nano_ethionamide",
            "nano_isoniazid",
            "nano_kanamycin",
            "nano_levofloxacin",
            "nano_linezolid",
            "nano_moxifloxacin",
            "nano_pretomanid",
            "nano_pyrazinamide",
            "nano_rifampicin",
            "nano_streptomycin",
            
            # Additional Remarks
            "remarks",
        ]
        # fields = TB_LABELS.keys()
        labels = ZONAL_LABELS
        
        widgets = {
            "screening": forms.HiddenInput(),
            "culture_method": forms.CheckboxSelectMultiple(),
            
            # Specimen Receipt
            "appearance": forms.Select(attrs={"class": "form-select"}),
            "date_sputum_received": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "sample_volume": forms.NumberInput(attrs={"class": "form-control"}),
            "unique_lab_no": forms.TextInput(attrs={"class": "form-control"}),
            
            # Culture
            "culture_performed": forms.Select(attrs={"class": "form-select"}),
            "microscopy_type": forms.Select(attrs={"class": "form-select"}),
            "microscopy_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "microscopy_results": forms.Select(attrs={"class": "form-select"}),
            
            # LJ Results
            "lj_inoculation_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "lj_results_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "lj_results": forms.Select(attrs={"class": "form-select"}),
            
            # MGIT Results
            "mgit_inoculation_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "mgit_results_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "mgit_results": forms.Select(attrs={"class": "form-select"}),
            
            # Culture Isolate
            "culture_isolate": forms.Select(attrs={"class": "form-select"}),
            "isolate_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "isolate_unique_lab_no": forms.TextInput(attrs={"class": "form-control"}),
            
            # Phenotypic DST
            "phenotypic_performed": forms.Select(attrs={"class": "form-select"}),
            "phenotypic_date_performed": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "phenotypic_date_results": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            
            "first_line_dst_performed": forms.Select(attrs={"class": "form-select"}),
            "first_line_dst_performed_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "first_line_dst_results_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            
            "second_line_dst_performed": forms.Select(attrs={"class": "form-select"}),
            "second_line_dst_performed_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "second_line_dst_results_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            
            # Phenotypic DST RESULTS
            "rifampicin": forms.Select(attrs={"class": "form-select"}),
            "isoniazid": forms.Select(attrs={"class": "form-select"}),
            "levofloxacin": forms.Select(attrs={"class": "form-select"}),
            "moxifloxacin": forms.Select(attrs={"class": "form-select"}),
            "bedaquiline": forms.Select(attrs={"class": "form-select"}),
            "linezolid": forms.Select(attrs={"class": "form-select"}),
            "clofazimine": forms.Select(attrs={"class": "form-select"}),
            "cycloserine": forms.Select(attrs={"class": "form-select"}),
            "terizidone": forms.Select(attrs={"class": "form-select"}),
            "ethambutol": forms.Select(attrs={"class": "form-select"}),
            "delamanid": forms.Select(attrs={"class": "form-select"}),
            "pyrazinamide": forms.Select(attrs={"class": "form-select"}),
            "imipenem": forms.Select(attrs={"class": "form-select"}),
            "cilastatin": forms.Select(attrs={"class": "form-select"}),
            "meropenem": forms.Select(attrs={"class": "form-select"}),
            "amikacin": forms.Select(attrs={"class": "form-select"}),
            "streptomycin": forms.Select(attrs={"class": "form-select"}),
            "ethionamide": forms.Select(attrs={"class": "form-select"}),
            "prothionamide": forms.Select(attrs={"class": "form-select"}),
            "para_aminosalicylic_acid": forms.Select(attrs={"class": "form-select"}),
            "pretomanid": forms.Select(attrs={"class": "form-select"}),
            
            # Xpert XDR
            "xpert_xdr_performed": forms.Select(attrs={"class": "form-select"}),
            "xpert_xdr_date_performed": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            
            # Xpert XDR RESULTS
            "xpert_xdr_isoniazid": forms.Select(attrs={"class": "form-select"}),
            "xpert_xdr_fluoroquinolones": forms.Select(attrs={"class": "form-select"}),
            "xpert_xdr_amikacin": forms.Select(attrs={"class": "form-select"}),
            "xpert_xdr_kanamycin": forms.Select(attrs={"class": "form-select"}),
            "xpert_xdr_capreomycin": forms.Select(attrs={"class": "form-select"}),
            "xpert_xdr_ethionamide": forms.Select(attrs={"class": "form-select"}),
            
            "lpa": forms.Select(attrs={"class": "form-select"}),

            # First-Line LPA
            "first_line_lpa": forms.Select(attrs={"class": "form-select"}),
            "first_line_lpa_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "first_line_drugs": forms.CheckboxSelectMultiple(),
            "lpa1_mtb": forms.Select(attrs={"class": "form-select"}),
            "lpa1_rif": forms.Select(attrs={"class": "form-select"}),
            "lpa1_inh": forms.CheckboxSelectMultiple(),
            
            
            # Second-Line LPA            
            "second_line_lpa": forms.Select(attrs={"class": "form-select"}),
            "second_line_lpa_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "second_line_drugs": forms.CheckboxSelectMultiple(),
            "lpa2_mtb": forms.Select(attrs={"class": "form-select"}),
            "lpa2_rfluoroquinolones": forms.Select(attrs={"class": "form-select"}),
            "lpa2_aminoglycosides": forms.Select(attrs={"class": "form-select"}),
            "lpa2_kanamycin": forms.Select(attrs={"class": "form-select"}),
            
            
            # Nanopore sequencing
            "nanopore_done": forms.Select(attrs={"class": "form-select"}),
            "nanopore_sequencing_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "epi_to_me": forms.Select(attrs={"class": "form-select"}),
            "epi_to_me_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "epi_to_me_version": forms.TextInput(attrs={"class": "form-control"}),
            "sequencing_results": forms.Select(attrs={"class": "form-select"}),
            "nanopore_results": forms.Select(attrs={"class": "form-select"}),
            "sequencing_delayed": forms.Select(attrs={"class": "form-select"}),
            "sequencing_delayed_days": forms.NumberInput(attrs={"class": "form-control"}),
            "sequencing_delayed_reasons": forms.CheckboxSelectMultiple(),
            "sequencing_delayed_others": forms.Textarea(attrs={"class": "form-control", "rows": 2}),

            
            # Nanopore sequencing Results
            "nano_amikacin": forms.Select(attrs={"class": "form-select"}),
            "nano_bedaquiline": forms.Select(attrs={"class": "form-select"}),
            "nano_capreomycin": forms.Select(attrs={"class": "form-select"}),
            "nano_clofazimine": forms.Select(attrs={"class": "form-select"}),
            "nano_delamanid": forms.Select(attrs={"class": "form-select"}),
            "nano_ethambutol": forms.Select(attrs={"class": "form-select"}),
            "nano_ethionamide": forms.Select(attrs={"class": "form-select"}),
            "nano_isoniazid": forms.Select(attrs={"class": "form-select"}),
            "nano_kanamycin": forms.Select(attrs={"class": "form-select"}),
            "nano_levofloxacin": forms.Select(attrs={"class": "form-select"}),
            "nano_linezolid": forms.Select(attrs={"class": "form-select"}),
            "nano_moxifloxacin": forms.Select(attrs={"class": "form-select"}),
            "nano_pretomanid": forms.Select(attrs={"class": "form-select"}),
            "nano_pyrazinamide": forms.Select(attrs={"class": "form-select"}),
            "nano_rifampicin": forms.Select(attrs={"class": "form-select"}),
            "nano_streptomycin": forms.Select(attrs={"class": "form-select"}),
            
            "remarks": forms.Textarea(attrs={"class": "form-control", "rows": 2}),   
            **sample_receipt.receipt_widgets(),
        }


    def __init__(self, *args, **kwargs):
        screening_instance = kwargs.pop("screening_instance", None)
        super().__init__(*args, **kwargs)
        if screening_instance:
            self.fields["screening"].initial = screening_instance.pk
            
        # ✅ order display by clinical code
        self.fields["appearance"].queryset = (
            SampleAppearance.objects.order_by("value")
        )
        
        self.fields["first_line_drugs"].queryset = (
            FirstLineDrugs.objects.order_by("value")
        )
        
        self.fields["lpa1_inh"].queryset = (
            INHResultLPA.objects.order_by("value")
        )
        
        self.fields["second_line_drugs"].queryset = (
            SecondLineDrugs.objects.order_by("value")
        )
        
        self.fields["nanopore_results"].queryset = (
            NanoporeSequencingResults.objects.order_by("value")
        )
        
        self.fields["sequencing_delayed_reasons"].queryset = (
            NanoporeSequencingDelayedReasons.objects.order_by("value")
        )

        # ✅ Make required fields
        self.fields["date_sputum_received"].required = True
        self.fields["appearance"].required = True
        self.fields["sample_volume"].required = True
        self.fields["unique_lab_no"].required = True
        self.fields["culture_performed"].required = True
        self.fields["xpert_xdr_performed"].required = True
        self.fields["lpa"].required = True
        self.fields["first_line_lpa"].required = True
        self.fields["second_line_lpa"].required = True
        self.fields["nanopore_done"].required = True
        relax_lpa_lines(self)  # first/second-line LPA: required only when LPA = Yes (see clean)
        sample_receipt.setup(self)

        
        # Keep readonly display in template
        self.readonly_screening = screening_instance

        # With runs recorded (section 7), the sequencing date comes from them
        if self.instance.pk and "nanopore_sequencing_date" in self.fields and self.instance.nanopore_runs.exists():
            self.fields["nanopore_sequencing_date"].disabled = True
            self.fields["nanopore_sequencing_date"].help_text = "From the Nanopore runs (section 7)."

        # Dar es Salaam (CTRL): only the Unique Lab Number and Remarks are entered
        # here; results come from the TBLIS upload and CTRL's own forms. Fields left
        # out of the form are not touched on save.
        self.lab_number_only = is_lab_number_only(screening_instance)
        if self.lab_number_only:
            for name in list(self.fields):
                if name not in LAB_NUMBER_ONLY_FIELDS and name != REASON:
                    del self.fields[name]
        else:
            # Other zones: the DST comes from TBLIS; here it is only shown. The isolate
            # number may be entered by CTRL or by the zone (results can come back to the zone).
            for name in CTRL_FIELDS[1:]:
                del self.fields[name]
            self.ctrl_values = ctrl_answers(self.instance, CTRL_FIELDS[1:])

    def clean_isolate_unique_lab_no(self):
        from nanopore.zonal_rules import isolate_number_problem
        value = (self.cleaned_data.get("isolate_unique_lab_no") or "").strip() or None
        problem = isolate_number_problem(value, self.instance)
        if problem:
            raise ValidationError(problem)
        return value

    def clean(self):
        cleaned_data = super().clean()
        if sample_receipt.is_no(cleaned_data.get("sputum_received")):
            sample_receipt.settle(self, cleaned_data)  # nothing below 1(a) is asked
        else:
            require_lpa_lines_when_done(self, cleaned_data)
            settle_nanopore(self, cleaned_data)
            sample_receipt.settle(self, cleaned_data)
        screening = cleaned_data.get("screening")
        if screening and self.instance.pk is None:
            if hasattr(screening, "zonal_laboratory"):
                raise ValidationError(f"This screening {screening} already has a zonal lab record.")
        return cleaned_data

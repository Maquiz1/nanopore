"""Forms > Nanopore Runs: every sequencing run, to find and open. Runs are entered in the Zonal Lab's Nanopore section."""
from django.urls import reverse
from django.views.generic import ListView

from nanopore.models import NanoporeRun
from nanopore.models.nanopore_run import FAILED, OUTCOMES, PASSED
from nanopore.zonal_sections import by_section
from options.models import NanoporeSequencingResults
from utils import access
from utils.access_mixins import FormAccessMixin
from utils.roles import get_role_context


class NanoporeRunListView(FormAccessMixin, ListView):
    access_form = access.ZONAL_LAB
    access_site_field = "zonal_lab__screening__site"
    model = NanoporeRun
    template_name = "nanopore/laboratory/zonal/nanopore_run_list.html"
    context_object_name = "runs"
    paginate_by = 25

    def get_queryset(self):
        qs = self.scope(NanoporeRun.objects.select_related(
            "zonal_lab__screening__site__district__region__zone", "nanopore_results", "failure_reason"))
        get = self.request.GET
        if get.get("zone"):
            qs = qs.filter(zonal_lab__screening__site__district__region__zone_id=get["zone"])
        if get.get("site"):
            qs = qs.filter(zonal_lab__screening__site_id=get["site"])
        if get.get("pid", "").strip():
            pid = get["pid"].strip()
            qs = qs.filter(zonal_lab__screening__pid__icontains=pid) | qs.filter(zonal_lab__unique_lab_no__icontains=pid)
        if get.get("outcome") in (PASSED, FAILED):
            qs = qs.filter(outcome=get["outcome"])
        if get.get("result"):
            qs = qs.filter(nanopore_results_id=get["result"])
        return qs.order_by("-run_date", "-pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_role_context(self.request.user))
        context["outcomes"] = OUTCOMES
        context["results"] = NanoporeSequencingResults.objects.order_by("value")
        context["total"] = context["paginator"].count if context.get("paginator") else len(context["runs"])
        sections = by_section()
        attempts = {}
        for run in context["runs"]:
            lab = run.zonal_lab
            if lab.pk not in attempts:
                attempts[lab.pk] = list(lab.nanopore_runs.values_list("pk", flat=True))
            run.attempt = attempts[lab.pk].index(run.pk) + 1
            run.open_url = (reverse("nanopore:zonal-lab-section", args=[lab.pk, "nanopore"]) if sections
                            else reverse("nanopore:zonal-laboratory-update", args=[lab.pk]))
        return context

# reports/views/queries/laboratory/zonal/data_zonal_quality_view.py

from utils import access
from utils.access_mixins import AnyFormAccessMixin
from django.views import View
from django.shortcuts import render
from django.apps import apps
from django.urls import reverse

from nanopore.zonal_sections import query_section

from reports.services.zonal_dq import get_zonal_dq
from reports.services.zonal_dq.problem_lists import query_label
from reports.services.substudy_queries import substudy_query_qs, visible_queries
from reports.views.queries.laboratory.query_pages import PREVIEW_ROWS, QueryPagesMixin

from utils.roles import get_role_context

class ZonalDataQualityView(QueryPagesMixin, AnyFormAccessMixin, View):
    access_forms = (access.ZONAL_LAB,)
    form_label, report_url_name, show_isolate = "Zonal Lab", "reports:zonal_quality_report", True

    def row_link(self, item, key=None):
        # The old Edit address: with "Zonal Lab by section" on, it opens the section that fixes the query
        section = query_section(key) if key else None
        return reverse("nanopore:zonal-laboratory-update", args=[item["id"]]) + (f"?section={section}" if section else "")

    template_name = "reports/data_quality/laboratory/zonal/data_zonal_quality_report.html"

    def get(self, request, *args, **kwargs):

        # Get model dynamically
        Zonal = apps.get_model("nanopore", "ZonalLaboratory")
        
        role_context = get_role_context(request.user)

        # Prepare zone and site mappings for template
        zones = {z.id: z.name for z in role_context.get("zones", [])}
        sites = {s.id: s.name for s in role_context.get("sites", [])}

        # Read filters from URL params
        zone_id = request.GET.get("zone")
        site_id = request.GET.get("site")

        zone_id = int(zone_id) if zone_id and zone_id.isdigit() else None
        site_id = int(site_id) if site_id and site_id.isdigit() else None
        
        # zone_id_int = int(zone_id) if zone_id and zone_id.isdigit() else None
        # site_id_int = int(site_id) if site_id and site_id.isdigit() else None
        selected_zone_name = zones.get(zone_id, "") if zone_id else "All Zones"
        selected_site_name = sites.get(site_id, "") if site_id else "All Sites"

        # Validate filters against allowed zones/sites
        if zone_id and zone_id not in zones:
            zone_id = None

        if site_id and site_id not in sites:
            site_id = None

        if request.GET.get("query"):
            return self.query_list(request, Zonal, request.GET["query"], zone_id, site_id, zones, sites)

        qs, stats, total_issues, problem_lists = get_zonal_dq(
            request.user,
            Zonal,
            zone_id,
            site_id,
            limit=PREVIEW_ROWS,
        )

        context = {
            "zones": zones,
            "sites": sites,
            "selected_zone": zone_id,
            "selected_site": site_id,
            "selected_zone_name": selected_zone_name,
            "selected_site_name": selected_site_name,
            "total_records": qs.count(),
            "stats": stats,
            **{f"count_{k}": v for k, v in stats.items()},
            "total_issues": total_issues,
            **self.preview_context(zone_id, site_id),
            **problem_lists,
            "receipt_queries": [
                {"key": key, "label": query_label(key), "count": stats.get(key, 0), "items": problem_lists.get(key, [])}
                for key in ("missing_sputum_received", "missing_sputum_not_received_reason", "missing_sputum_not_received_other")
            ],
            "substudy_checks": [
                (query, substudy_query_qs(request.user, query, zone_id, site_id).count())
                for query in visible_queries(request.user)
                if query.key in ("ss2_no_zonal", "ss4_with_zonal")
            ],
        }

        return render(request, self.template_name, context)

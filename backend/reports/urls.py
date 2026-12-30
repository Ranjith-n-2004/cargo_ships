from .scenario_pdf import ScenarioPDF
from django.urls import path
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import ReportRecord
class ReportView(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self,request):
        qs=ReportRecord.objects.all()
        category=request.query_params.get('category')
        start=request.query_params.get('start_date')
        end=request.query_params.get('end_date')
        if category: qs=qs.filter(category=category)
        if start: qs=qs.filter(period_start__gte=start)
        if end: qs=qs.filter(period_end__lte=end)
        return Response([{'id':str(x.id),'category':x.category,'title':x.title,'generatedAt':x.generated_at.isoformat(),
            'periodStart':x.period_start.isoformat(),'periodEnd':x.period_end.isoformat(),'columns':x.columns,'rows':x.rows} for x in qs])
urlpatterns=[path('scenario-pdf/',ScenarioPDF.as_view()),path('',ReportView.as_view())]

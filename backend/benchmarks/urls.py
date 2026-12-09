from django.urls import path
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import BenchmarkResult
class BenchmarkView(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self,request):
        qs=BenchmarkResult.objects.all()
        algorithm=request.query_params.get('algorithm')
        problem=request.query_params.get('problemScale')
        if algorithm: qs=qs.filter(algorithm=algorithm)
        if problem: qs=qs.filter(problem_scale=problem)
        return Response([{'id':str(x.id),'algorithm':x.algorithm,'problemScale':x.problem_scale,'hypervolume':x.hypervolume,
            'convergenceRate':x.convergence_rate,'runtimeSeconds':x.runtime_seconds,'generations':x.generations,
            'paretoFrontSize':x.pareto_front_size,'generationalProgress':x.generational_progress,'summary':x.summary} for x in qs])
urlpatterns=[path('',BenchmarkView.as_view())]

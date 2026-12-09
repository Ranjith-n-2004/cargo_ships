import json
from pathlib import Path

from django.conf import settings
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
        records=[{'id':str(x.id),'algorithm':x.algorithm,'problemScale':x.problem_scale,'hypervolume':x.hypervolume,
            'convergenceRate':x.convergence_rate,'runtimeSeconds':x.runtime_seconds,'generations':x.generations,
            'paretoFrontSize':x.pareto_front_size,'generationalProgress':x.generational_progress,'summary':x.summary,
            'dataClassification':x.provenance.get('dataClassification','UNKNOWN'),'provenance':x.provenance} for x in qs]
        if records:
            return Response(records)

        project_root=Path(settings.BASE_DIR).parent
        benchmark_root=project_root/'data'/'Phase_9_Benchmarking'
        sources=[
            ('NSGA-II','Cell_09_NSGA_II','Cell_09_NSGA_II_Validation.json',9),
            ('GA','Cell_10_GA','Cell_10_GA_Validation.json',10),
            ('PSO','Cell_11_PSO','Cell_11_PSO_Validation.json',11),
            ('QIEA','Cell_12_QIEA','Cell_12_QIEA_Validation.json',12),
            ('MO-QPSO','Cell_13_MO_QPSO','Cell_13_MO_QPSO_Validation.json',13),
        ]
        records=[]
        for algorithm,folder,filename,cell in sources:
            if algorithm and request.query_params.get('algorithm') and algorithm != request.query_params.get('algorithm'):
                continue
            try:
                report=json.loads((benchmark_root/folder/filename).read_text(encoding='utf-8'))
            except (OSError,json.JSONDecodeError):
                continue
            records.append({
                'id':f'phase9-{algorithm.lower().replace("-", "-")}',
                'algorithm':algorithm,
                'problemScale':'Phase 9 simulated fleet (6 voyages; 1,500 feasible combinations)',
                'hypervolume':report.get('Hypervolume'),
                'convergenceRate':None,
                'runtimeSeconds':report.get('Runtime_Seconds'),
                'generations':report.get('Generations'),
                'paretoFrontSize':report.get('Pareto_Archive_Size'),
                'generationalProgress':[],
                'summary':f"SIMULATED research benchmark. {report.get('Implementation','')} Per-generation convergence data was not saved; not operational validation.",
                'dataClassification':'SIMULATED',
                'provenance':{
                    'notebook':'notebooks/experiments/Phase_9_Benchmarking_and_Performance_Evaluation.ipynb',
                    'notebookCell':cell,
                    'randomSeed':report.get('Random_Seed'),
                    'populationSize':report.get('Population_Size'),
                    'generations':report.get('Generations'),
                    'objectiveEvaluationBudget':report.get('Objective_Evaluation_Budget'),
                    'actualObjectiveEvaluations':report.get('Actual_Objective_Evaluations'),
                    'feasibleArchive':report.get('Feasible_Archive'),
                    'archiveNonDominated':report.get('Archive_Non_Dominated'),
                    'notebookValidationPassed':report.get('NSGA_II_Validation_Passed',report.get('GA_Validation_Passed',report.get('PSO_Validation_Passed',report.get('QIEA_Validation_Passed',report.get('MO_QPSO_Validation_Passed'))))),
                    'realWorldValidation':False,
                },
            })
        return Response(records)
urlpatterns=[path('',BenchmarkView.as_view())]

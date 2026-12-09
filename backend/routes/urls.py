import json
from pathlib import Path

from django.conf import settings
from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
class RouteUnavailable(APIView):
    authentication_classes=()
    permission_classes=(AllowAny,)
    def post(self,request):
        return Response({'detail':'Route planning data source is unavailable. No route was generated.'},status=503)


class ResearchRouteSummary(APIView):
    authentication_classes=()
    permission_classes=(AllowAny,)

    def get(self, request):
        project_root = Path(settings.BASE_DIR).parent
        report_path = project_root / 'reports' / 'maritime_route_evaluation' / 'final_provisional_route_evaluation.json'
        try:
            report = json.loads(report_path.read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            return Response({'detail': 'Saved route research evaluation is unavailable.'}, status=503)
        return Response({
            'dataClassification': 'RESEARCH',
            'operationallyValidated': False,
            'routeId': report.get('Route_ID'),
            'origin': report.get('Origin_Port_Name'),
            'destination': report.get('Destination_Port_Name'),
            'aisEvidenceClass': report.get('AIS_Evidence_Class'),
            'aisTransitionCount': int(report.get('AIS_Transition_Count', 0)),
            'uniqueVessels': int(report.get('Unique_Vessels', 0)),
            'graphPathStatus': report.get('Graph_Path_Status'),
            'graphPathNodeCount': int(report.get('Graph_Path_Node_Count', 0)),
            'selectedGraphPathDistanceNm': report.get('Selected_Graph_Path_Distance_NM'),
            'originPortAccessStatus': report.get('Origin_Port_Access_Status'),
            'destinationPortAccessStatus': report.get('Destination_Port_Access_Status'),
            'navigablePortToPortDistanceNm': report.get('Navigable_Port_To_Port_Distance_NM'),
            'selectionStatus': report.get('Route_Selection_Status'),
            'optimizationEligibility': report.get('Optimization_Eligibility'),
            'limitation': report.get('Validation_Limitation'),
            'evaluatedAt': report.get('Evaluation_Date_UTC'),
        })


urlpatterns=[path('plan/',RouteUnavailable.as_view()),path('research-summary/',ResearchRouteSummary.as_view())]

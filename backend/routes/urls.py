import ast
import csv
import math
import json
from pathlib import Path

from django.conf import settings
from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from .preview import PortDirectory, RoutePreview


class RouteUnavailable(APIView):
    authentication_classes=()
    permission_classes=(AllowAny,)
    def post(self,request):
        return Response({'detail':'Route planning data source is unavailable. No route was generated.'},status=503)


def read_paths(folder, report):
    paths = []
    with (folder / 'route_00057_alternative_path_validation.csv').open(encoding='utf-8-sig', newline='') as file:
        for row in csv.DictReader(file):
            points = [[float(lat), float(lon)] for lon, lat in ast.literal_eval(row['Path_Nodes'])]
            distance = float(row['Geodesic_Length_KM']) / 1.852
            if (len(points) != int(row['Path_Node_Count']) or len(points) < 2 or
                    not math.isfinite(distance) or distance <= 0 or
                    any(not (-90 <= lat <= 90 and -180 <= lon <= 180) for lat, lon in points)):
                raise ValueError('Invalid research geometry')
            paths.append(dict(number=int(row['Alternative_Number']), points=points,
                              distanceNm=distance, landSamples=int(row['Land_Samples'])))
    selected = next((p for p in paths if p['number'] == 5), None)
    if (report['Route_ID'] != 'ROUTE_00057' or not selected or selected['landSamples'] or
            not math.isclose(selected['distanceNm'], report['Selected_Graph_Path_Distance_NM'])):
        raise ValueError('Geometry does not match the research report')
    return paths, selected


class ResearchRouteSummary(APIView):
    authentication_classes=()
    permission_classes=(AllowAny,)

    def get(self, request):
        project_root = Path(settings.BASE_DIR).parent
        report_path = project_root / 'reports' / 'maritime_route_evaluation' / 'final_provisional_route_evaluation.json'
        try:
            report = json.loads(report_path.read_text(encoding='utf-8'))
            paths, selected = read_paths(report_path.parent, report)
        except (OSError, ValueError, TypeError, SyntaxError, KeyError, csv.Error, StopIteration):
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
            'graphPathNodeCount': len(selected['points']),
            'paths': paths,
            'selectedPath': selected['number'],
            'originPoint': [report['Origin_Latitude'], report['Origin_Longitude']],
            'destinationPoint': [report['Destination_Latitude'], report['Destination_Longitude']],
            'selectedGraphPathDistanceNm': report.get('Selected_Graph_Path_Distance_NM'),
            'originPortAccessStatus': report.get('Origin_Port_Access_Status'),
            'destinationPortAccessStatus': report.get('Destination_Port_Access_Status'),
            'navigablePortToPortDistanceNm': report.get('Navigable_Port_To_Port_Distance_NM'),
            'selectionStatus': report.get('Route_Selection_Status'),
            'optimizationEligibility': report.get('Optimization_Eligibility'),
            'limitation': report.get('Validation_Limitation'),
            'evaluatedAt': report.get('Evaluation_Date_UTC'),
        })


urlpatterns = [
    path('ports/', PortDirectory.as_view()),
    path('preview/', RoutePreview.as_view()),
    path('plan/', RouteUnavailable.as_view()),
    path('research-summary/', ResearchRouteSummary.as_view()),
]

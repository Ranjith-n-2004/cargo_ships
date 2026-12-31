"""Illustrative offshore routes. Never write distances to operational voyages."""
import csv
import math
from functools import lru_cache
from threading import Lock

import networkx as nx
import searoute as sr
from django.conf import settings
from rest_framework.response import Response
from rest_framework.views import APIView


@lru_cache(maxsize=1)
def directory():
    path = (settings.BASE_DIR.parent / 'data/global_maritime_validation'
            / 'NGA_World_Port_Index/Global_Port_Records_Audited.csv')
    ports = {}
    with path.open(encoding='utf-8-sig', newline='') as file:
        for row in csv.DictReader(file):
            if row['Coordinate_Valid'] != 'True' or row['Review_Flag']:
                continue
            lon, lat = float(row['Enhanced_Longitude']), float(row['Enhanced_Latitude'])
            if -180 <= lon <= 180 and -85 <= lat <= 85:
                code = row['index_no']
                ports[code] = dict(id=code, name=row['port_name'].strip().title(),
                                   country=row['country'].strip(), point=[lat, lon])
    return ports


class PortDirectory(APIView):
    def get(self, request):
        try:
            ports = directory()
        except OSError:
            return Response({'detail': 'Port directory unavailable.'}, status=503)
        return Response(sorted(ports.values(), key=lambda port: port['name']))


# The library sets restrictions on its shared graph during each search.
route_lock = Lock()


@lru_cache(maxsize=256)
def preview(origin, destination):
    with route_lock:
        graph = sr.setup_M()
        ends = [graph.kdtree.query(point) for point in (origin, destination)]
        # Avoid the straight line fallback when both ports snap to the same node.
        if ends[0] == ends[1]:
            return None
        gaps = [sr.utils.distance(point, node, units='km') / 1.852
                for point, node in zip((origin, destination), ends)]
        # Omit distant matches, particularly inland ports with no nearby sea lane.
        if max(gaps) > 50:
            return None
        try:
            route = sr.searoute(origin, destination, M=graph, units='km')
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None
    points = route.geometry.coordinates
    nm = route.properties['length'] / 1.852
    if len(points) < 2 or not math.isfinite(nm) or nm <= 0:
        return None
    # Keep consecutive longitudes close for Leaflet at the date line.
    track = []
    previous = origin[0]
    for lon, lat in points:
        lon += 360 * round((previous - lon) / 360)
        track.append([lat, lon])
        previous = lon
    return dict(points=track, distanceNm=nm, gapsNm=gaps, operationallyValidated=False)


class RoutePreview(APIView):
    def get(self, request):
        try:
            ports = directory()
            a, b = (ports.get(request.query_params.get(key)) for key in ('origin', 'destination'))
            if not a or not b or a == b:
                return Response({'detail': 'Choose two different ports from the list.'}, status=400)
            result = preview(tuple(reversed(a['point'])), tuple(reversed(b['point'])))
        except OSError:
            return Response({'detail': 'Route data unavailable.'}, status=503)
        if not result:
            return Response({'detail': 'No suitable sea path for these ports. Try another nearby port.'}, status=422)
        return Response(result)

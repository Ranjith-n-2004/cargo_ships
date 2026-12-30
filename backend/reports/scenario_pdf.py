"""Generate a session estimate PDF without creating operational records."""
from html import escape
from math import isclose, isfinite, fsum
from threading import Lock

import pymupdf
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

# MuPDF document operations must not run concurrently in one worker.
pdf_lock = Lock()


class Line(serializers.Serializer):
    label = serializers.CharField(max_length=160)
    name = serializers.CharField(max_length=200)
    fuelType = serializers.CharField(max_length=32)
    hours = serializers.FloatField(min_value=0)
    fuel = serializers.FloatField(min_value=0)
    price = serializers.FloatField(min_value=0)
    factor = serializers.FloatField(min_value=0)
    cost = serializers.FloatField(min_value=0)
    co2 = serializers.FloatField(min_value=0)

    def validate(self, row):
        for key in ('hours', 'fuel', 'price', 'factor', 'cost', 'co2'):
            if not isfinite(row[key]) or row[key] > 1e20:
                raise serializers.ValidationError('Invalid numeric value.')
        if not row['hours'] or not row['price'] or not row['factor']:
            raise serializers.ValidationError('Hours, price and emission factor must be positive.')
        if not (isclose(row['fuel'] * row['price'], row['cost']) and
                isclose(row['fuel'] * row['factor'], row['co2'])):
            raise serializers.ValidationError('Fuel, cost and emissions do not reconcile.')
        return row


class Snapshot(serializers.Serializer):
    source = serializers.ChoiceField(choices=['fleet', 'voyage'])
    rows = Line(many=True, allow_empty=False, max_length=120)
    context = serializers.CharField(max_length=300)


def render_pdf(data):
    rows = data['rows']
    fleet = data['source'] == 'fleet'
    title = 'Fleet assignment' if fleet else 'Voyage prediction'
    method = 'Constant vessel fuel rates' if fleet else 'QPSO-tuned XGBoost'
    note = ('Base and auxiliary rates remain constant. The calculation excludes port time, weather and repositioning.'
            if fleet else 'Experimental estimate using segment readings. Cargo vessel accuracy remains unverified.')
    totals = [fsum(row[k] for row in rows) for k in ('fuel', 'co2', 'cost', 'hours')]
    stamp = timezone.now().strftime('%d %b %Y   %H:%M UTC')
    with pdf_lock, pymupdf.open() as doc:
        doc.set_metadata({'title': 'Green Fleet | ' + title, 'author': 'Green Fleet'})
        for offset in range(0, len(rows), 6):
            page = doc.new_page(width=595, height=842)
            navy, teal = (0.05, 0.16, 0.23), (0.02, 0.44, 0.39)

            def text(x, y, value, size=10, color=navy, bold=False):
                page.insert_text((x, y), value, fontsize=size, color=color, fontname='hebo' if bold else 'helv')

            def box(x, y, w, h, value, size=10):
                page.insert_htmlbox((x, y, x+w, y+h), escape(value),
                                    css=f'* {{ font-family: sans-serif; color: #113248; font-size: {size}pt; }}')

            page.draw_rect((0, 0, 595, 134), fill=navy, color=None)
            text(32, 33, 'GREEN FLEET   /   COURSE PROJECT', 10, (0.35, 0.9, 0.76), True)
            text(421, 33, stamp, 9, (1, 1, 1))
            text(32, 79, title, 27, (1, 1, 1), True)
            text(33, 109, method + '   /   Scenario estimate', 12, (0.86, 0.94, 0.97))
            for i, label in enumerate(['Fuel (kg)', 'CO2 (kg)', 'Cost (INR)', 'Ship hours']):
                x = 32 + 134 * i
                page.draw_rect((x, 152, x+127, 215), fill=(0.92, 0.97, 0.96), color=None)
                text(x+8, 171, label, 9, teal, True)
                box(x+7, 180, 113, 29, f'{totals[i]:,.2f}', 14)
            box(32, 227, 531, 41, data['context'], 10)
            text(32, 291, 'Voyage assignments' if fleet else 'Segment breakdown', 15, navy, True)
            cols = [32, 214, 276, 361, 463]
            for x, label in zip(cols, ['Voyage / vessel', 'Hours', 'Fuel kg', 'Cost INR', 'CO2 kg']):
                text(x, 317, label, 9, teal, True)
            for j, row in enumerate(rows[offset:offset+6]):
                y = 326 + j * 57
                page.draw_line((32, y), (563, y), color=(0.82, 0.87, 0.89))
                box(31, y+3, 178, 32, row['label'] + ' / ' + row['name'])
                for x, width, k in zip(cols[1:], [58, 81, 98, 100], ['hours', 'fuel', 'cost', 'co2']):
                    box(x-1, y+5, width, 24, f'{row[k]:,.2f}')
                box(31, y+35, 530, 18, f"{row['fuelType']}   |   INR {row['price']:.6g}/kg   |   {row['factor']:.6g} kg CO2/kg fuel", 9)
            text(32, 699, 'Method and limits', 12, teal, True)
            box(31, 710, 532, 76, note + ' Fuel mass is multiplied by the assumed price and emission factor separately. Totals use unrounded rows. This session snapshot is for classroom comparison only.')
            page.draw_line((32, 796), (563, 796), color=teal)
            text(32, 817, 'GREEN FLEET   /   EXPERIMENTAL', 9, teal, True)
            text(483, 817, f'Page {offset//6+1} of {(len(rows)+5)//6}', 9)
        doc.subset_fonts()
        return doc.tobytes(garbage=4, deflate=True)


class ScenarioPDF(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        snapshot = Snapshot(data=request.data)
        snapshot.is_valid(raise_exception=True)
        response = HttpResponse(render_pdf(snapshot.validated_data), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="green-fleet-scenario.pdf"'
        response['Cache-Control'] = 'private, no-store'
        return response

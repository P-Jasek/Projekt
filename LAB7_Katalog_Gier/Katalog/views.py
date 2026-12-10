import json
from decimal import Decimal, InvalidOperation
from django.db import IntegrityError
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Gra


def index(request):
    return render(request, 'Katalog/index.html')


def api_gry_list(request):
    gry_qs = Gra.objects.all().order_by('tytul')

    dostepna_param = request.GET.get('dostepna', None)
    if dostepna_param is not None:
        if dostepna_param.lower() in ['true', '1']:
            gry_qs = gry_qs.filter(dostepna=True)
        elif dostepna_param.lower() in ['false', '0']:
            gry_qs = gry_qs.filter(dostepna=False)

    gry_qs = gry_qs[:10]

    data = []
    for g in gry_qs:
        data.append({
            'id': g.id,
            'tytul': g.tytul,
            'gatunek': g.gatunek,
            'opis': g.opis,
            'rok_wydania': g.rok_wydania,
            'dostepna': g.dostepna,
            'wydawca': g.wydawca,
            'ocena': str(g.ocena) if g.ocena else None,
        })

    return JsonResponse({'items': data})

@require_POST
def api_gry_add(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {'ok': False, 'error': 'Niepoprawny format JSON.'},
            status=400
        )

    if not isinstance(data, dict):
        return JsonResponse(
            {'ok': False, 'error': 'Oczekiwano obiektu JSON.'},
            status=400
        )

    tytul = str(data.get('tytul', '')).strip()
    gatunek = str(data.get('gatunek', '')).strip()
    opis = str(data.get('opis', '')).strip()
    rok_raw = str(data.get('rok_wydania', '')).strip()
    wydawca = str(data.get('wydawca', '')).strip() or 'Brak danych'
    ocena_raw = str(data.get('ocena', '')).strip()
    dostepna = bool(data.get('dostepna', True))

    if not tytul:
        return JsonResponse({'ok': False, 'error': 'Pole "Tytuł gry" jest wymagane.'}, status=400)
    if len(tytul) > 100:
        return JsonResponse({'ok': False, 'error': 'Tytuł gry może mieć maksymalnie 100 znaków.'}, status=400)

    if not gatunek:
        return JsonResponse({'ok': False, 'error': 'Pole "Gatunek" jest wymagane.'}, status=400)
    if len(gatunek) > 50:
        return JsonResponse({'ok': False, 'error': 'Gatunek może mieć maksymalnie 50 znaków.'}, status=400)

    if not opis:
        return JsonResponse({'ok': False, 'error': 'Pole "Opis gry" jest wymagane.'}, status=400)

    if not rok_raw:
        return JsonResponse({'ok': False, 'error': 'Pole "Rok wydania" jest wymagane.'}, status=400)
    try:
        rok_wydania = int(rok_raw)
    except ValueError:
        return JsonResponse({'ok': False, 'error': 'Rok wydania musi być liczbą całkowitą.'}, status=400)
    if rok_wydania < 1970 or rok_wydania > 2026:
        return JsonResponse({'ok': False, 'error': 'Rok wydania musi być z przedziału 1970–2026.'}, status=400)

    if len(wydawca) > 100:
        return JsonResponse({'ok': False, 'error': 'Nazwa wydawcy może mieć maksymalnie 100 znaków.'}, status=400)

    ocena = None
    if ocena_raw:
        try:
            ocena = Decimal(ocena_raw.replace(',', '.'))
        except InvalidOperation:
            return JsonResponse({'ok': False, 'error': 'Ocena musi być poprawną liczbą (np. 8.5).'}, status=400)
        if ocena < Decimal('0.0') or ocena > Decimal('10.0'):
            return JsonResponse({'ok': False, 'error': 'Ocena musi mieścić się w przedziale od 0.0 do 10.0.'}, status=400)

    try:
        gra = Gra.objects.create(
            tytul=tytul,
            gatunek=gatunek,
            opis=opis,
            rok_wydania=rok_wydania,
            wydawca=wydawca,
            ocena=ocena,
            dostepna=dostepna
        )
    except IntegrityError:
        return JsonResponse(
            {'ok': False, 'error': 'Błąd spójności danych podczas zapisu do bazy.'},
            status=400
        )

    return JsonResponse(
        {
            'ok': True,
            'item': {
                'id': gra.id,
                'tytul': gra.tytul,
                'gatunek': gra.gatunek,
                'opis': gra.opis,
                'rok_wydania': gra.rok_wydania,
                'dostepna': gra.dostepna,
                'wydawca': gra.wydawca,
                'ocena': str(gra.ocena) if gra.ocena is not None else None,
            }
        },
        status=201
    )
def cors_test(request):
    return JsonResponse({
        "message": "Odpowiedz z Django",
        "status": "ok"
    })
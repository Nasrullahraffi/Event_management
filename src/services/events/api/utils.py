# src/services/events/api/utils_explore.py
from datetime import timedelta
from math import radians, cos, sin, asin, sqrt

from django.utils import timezone
from django.db.models import Count, Q

from ..models import EventStatus, Category, Booking, BookingStatus

EARTH_RADIUS_KM = 6371.0


def _haversine_km(lat1, lon1, lat2, lon2):
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))


def build_explore_sections(
    request,
    base_qs,
    serialize,  # callable: serialize(queryset_or_list, many=True) -> list[dict]
    *,
    default_limit: int = 8,
    default_soon_days: int = 14,
    include_sections: list[str] | None = None,  # e.g. ["featured","popular","soon","category","near"]
):
    """
    Build sectioned explore payload from a base Event queryset.

    Parameters
    ----------
    request : DRF request
    base_qs : QuerySet[Event]   (ideally select_related/prefetch already applied)
    serialize : callable        serialize(qs_or_list, many=True) -> list[dict]
                                 e.g. lambda qs, many=True: EventSerializer(qs, many=many, context={'request': request}).data
    default_limit : int         max items per section if ?limit= is not provided
    default_soon_days : int     lookahead window for "Happening Soon" if ?soon_days= not provided
    include_sections : list[str]|None
                                if provided, only these keys are included (keys: featured, popular, soon, category, near)

    Query params the function understands:
      - limit (int, default default_limit)
      - soon_days (int, default default_soon_days)
      - category (id or slug)
      - lat, lng (floats)
      - radius_km (float, default 20)
    """
    p = request.query_params
    now = timezone.now()

    # sanitize inputs
    try:
        limit = int(p.get("limit", default_limit))
    except (TypeError, ValueError):
        limit = default_limit

    try:
        soon_days = int(p.get("soon_days", default_soon_days))
    except (TypeError, ValueError):
        soon_days = default_soon_days

    try:
        radius_km = float(p.get("radius_km", 20))
    except (TypeError, ValueError):
        radius_km = 20.0

    category_param = p.get("category")
    lat = p.get("lat")
    lng = p.get("lng")

    # base scope: published and not ended
    qs_base = base_qs.filter(status=EventStatus.PUBLISHED, end_at__gte=now)

    sections = []
    want = set(include_sections or ["featured", "popular", "soon", "category", "near"])

    # 1) Featured
    if "featured" in want:
        featured_qs = (
            qs_base.exclude(cover_image__isnull=True)
                   .exclude(cover_image__exact="")
                   .order_by("-published_at", "-created_at")[:limit]
        )
        if featured_qs:
            sections.append({
                "key": "featured",
                "title": "Featured",
                "items": serialize(featured_qs, many=True),
            })

    # 2) Popular (confirmed bookings in last 90 days)
    if "popular" in want:
        recent_window_start = now - timedelta(days=90)
        popular_qs = (
            qs_base.annotate(popularity=Count(
                "bookings",
                filter=Q(bookings__status=BookingStatus.CONFIRMED,
                         bookings__created_at__gte=recent_window_start)
            ))
            .order_by("-popularity", "start_at")[:limit]
        )
        if popular_qs:
            sections.append({
                "key": "popular",
                "title": "Popular",
                "meta": {"window_days": 90},
                "items": serialize(popular_qs, many=True),
            })

    # 3) Happening Soon
    if "soon" in want:
        soon_qs = (
            qs_base.filter(start_at__gte=now, start_at__lte=now + timedelta(days=soon_days))
                   .order_by("start_at")[:limit]
        )
        if soon_qs:
            sections.append({
                "key": "happening_soon",
                "title": "Happening Soon",
                "meta": {"window_days": soon_days},
                "items": serialize(soon_qs, many=True),
            })

    # 4) Category sections
    if "category" in want:
        if category_param:
            # resolve id or slug
            cat_obj = None
            try:
                if str(category_param).isdigit():
                    cat_obj = Category.objects.get(id=int(category_param))
                else:
                    cat_obj = Category.objects.get(slug=category_param)
            except Category.DoesNotExist:
                cat_obj = None

            if cat_obj:
                cat_qs = qs_base.filter(categories=cat_obj).order_by("start_at")[:limit]
                sections.append({
                    "key": "category",
                    "title": f"Top in {cat_obj.name}",
                    "items": serialize(cat_qs, many=True),
                })
        else:
            # top categories by active events
            top_cats = (
                Category.objects
                        .filter(event__in=qs_base)
                        .annotate(active_events=Count("event", filter=Q(event__in=qs_base)))
                        .order_by("-active_events", "name")[:5]
            )
            cat_groups = []
            for cat in top_cats:
                cat_events = qs_base.filter(categories=cat).order_by("start_at")[: min(limit, 6)]
                if cat_events:
                    cat_groups.append({
                        "category": {"id": cat.id, "name": cat.name, "slug": cat.slug},
                        "items": serialize(cat_events, many=True),
                    })
            if cat_groups:
                sections.append({
                    "key": "by_category",
                    "title": "Browse by Category",
                    "groups": cat_groups,
                })

    # 5) Near You
    if "near" in want and lat and lng:
        try:
            lat_f = float(lat)
            lng_f = float(lng)
            # bounding box first
            lat_delta = radius_km / 111.0
            lng_delta = radius_km / (111.0 * max(cos(radians(lat_f)), 0.01))
            candidate_qs = (
                qs_base.filter(
                    venue__lat__isnull=False, venue__lng__isnull=False,
                    venue__lat__gte=lat_f - lat_delta, venue__lat__lte=lat_f + lat_delta,
                    venue__lng__gte=lng_f - lng_delta, venue__lng__lte=lng_f + lng_delta,
                )
                .select_related("venue")
            )
            enriched = []
            for e in candidate_qs:
                v = e.venue
                d = _haversine_km(lat_f, lng_f, float(v.lat), float(v.lng))
                if d <= radius_km:
                    enriched.append((d, e))
            enriched.sort(key=lambda t: t[0])
            near_events = [e for d, e in enriched[:limit]]
            if near_events:
                payload = serialize(near_events, many=True)
                # annotate distance_km
                for idx, (d, _) in enumerate(enriched[:limit]):
                    payload[idx]["distance_km"] = round(d, 2)
                sections.append({
                    "key": "near_you",
                    "title": "Near You",
                    "meta": {"radius_km": radius_km},
                    "items": payload,
                })
        except (TypeError, ValueError):
            pass

    return sections

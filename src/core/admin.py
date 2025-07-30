from django.contrib import admin

from .models import (
    Country, Application, City, Wisdom, Interest, Day, GameCategory, Vibe
)


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('name', 'short_name', 'tagline', 'is_active', 'created_on')


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'short_name', 'language', 'currency', 'phone_code', 'is_active', 'created_on')


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'country', 'is_active', 'created_on')


@admin.register(Interest)
class InterestAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'added_by_user', 'is_active', 'created_on')


@admin.register(Wisdom)
class WisdomAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'added_by_user', 'is_active', 'created_on')


@admin.register(Vibe)
class ModelNameAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'added_by_user', 'is_active', 'created_on')


@admin.register(Day)
class ModelAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(GameCategory)
class ModelAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_active', 'created_on')



from django.contrib import admin
from .models import Run, AdFocusGroup, Persona

@admin.register(Run)
class RunAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at', 'stimulus')
    ordering = ('-created_at',)

@admin.register(Persona)
class PersonaAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)

@admin.register(AdFocusGroup)
class AdFocusGroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'persona', 'stimulus', 'overall_score', 'created_at')
    list_filter = ('persona', 'created_at')
    ordering = ('-created_at',)
    search_fields = ('stimulus', 'persona__name')
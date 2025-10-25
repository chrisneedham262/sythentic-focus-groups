from django.urls import path
from .views import home_view, focus_group_view, run_history, ad_focus_group_view, ad_focus_group_history, ad_focus_group_analytics, bulk_ad_focus_group_view

urlpatterns = [
    path('', home_view, name='home'),
    path('focus-group/', focus_group_view, name='focus_group'),
    path('focus-group/history/', run_history, name='focus_group_history'),
    path('ad-focus-group/', ad_focus_group_view, name='ad_focus_group'),
    path('ad-focus-group/history/', ad_focus_group_history, name='ad_focus_group_history'),
    path('ad-focus-group/analytics/', ad_focus_group_analytics, name='ad_focus_group_analytics'),
    path('ad-focus-group/bulk/', bulk_ad_focus_group_view, name='bulk_ad_focus_group'),
]
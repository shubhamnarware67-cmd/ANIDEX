"""
AniDex - Anime URL Patterns
Developed by: Shubham Narware
"""

from django.urls import path
from . import views

urlpatterns = [
    path('',                          views.home,            name='home'),
    path('browse/',                   views.browse,          name='browse'),
    path('trending/',                 views.trending,        name='trending'),
    path('mood/',                     views.mood_picker,     name='mood_picker'),
    path('random/',                   views.random_anime,    name='random_anime'),
    path('premium/',                  views.premium,         name='premium'),
    path('search/',                   views.search,          name='search'),
    path('profile/',                  views.my_profile,      name='profile'),
    path('watchlist/',                views.my_watchlist,    name='watchlist'),

    path('anime/<slug:slug>/',                      views.anime_detail,    name='anime_detail'),
    path('anime/<slug:slug>/watch/<int:ep_num>/',   views.watch_episode,   name='watch_episode'),
    path('anime/<slug:slug>/comment/',              views.post_comment,    name='post_comment'),
    path('anime/<slug:slug>/watchlist/',            views.toggle_watchlist,name='toggle_watchlist'),
]

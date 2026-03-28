"""
AniDex - Admin Configuration
Developed by: Shubham Narware
"""

from django.contrib import admin
from .models import Anime, Episode, WatchHistory, Watchlist, Comment, UserProfile


class EpisodeInline(admin.TabularInline):
    model  = Episode
    extra  = 1
    fields = ('episode_number', 'title', 'duration', 'video_url', 'is_free')


@admin.register(Anime)
class AnimeAdmin(admin.ModelAdmin):
    list_display    = ('title', 'genre', 'status', 'rating', 'is_premium', 'is_trending', 'is_featured', 'views')
    list_filter     = ('genre', 'status', 'is_premium', 'is_trending', 'is_featured')
    search_fields   = ('title', 'description')
    prepopulated_fields = {'slug': ('title',)}
    list_editable   = ('is_premium', 'is_trending', 'is_featured')
    inlines         = [EpisodeInline]
    readonly_fields = ('views', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'slug', 'description', 'thumbnail', 'trailer_url')
        }),
        ('Classification', {
            'fields': ('genre', 'mood', 'status', 'release_year', 'total_episodes', 'rating')
        }),
        ('Visibility', {
            'fields': ('is_premium', 'is_trending', 'is_featured')
        }),
        ('Stats', {
            'fields': ('views', 'created_at', 'updated_at')
        }),
    )


@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display  = ('anime', 'episode_number', 'title', 'duration', 'is_free')
    list_filter   = ('anime', 'is_free')
    search_fields = ('title', 'anime__title')


@admin.register(WatchHistory)
class WatchHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'episode', 'progress', 'completed', 'last_watched')
    list_filter  = ('completed',)


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'anime', 'added_at')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'anime', 'body', 'created_at')
    list_filter  = ('anime',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_premium', 'premium_expiry', 'total_watched')
    list_filter  = ('is_premium',)

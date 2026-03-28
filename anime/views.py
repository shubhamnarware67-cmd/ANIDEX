"""
AniDex - Anime Views
Developed by: Shubham Narware
"""

import random
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Anime, Episode, WatchHistory, Watchlist, Comment, UserProfile


# ─── HOME ────────────────────────────────────────────────────────────────────

def home(request):
    featured    = Anime.objects.filter(is_featured=True).first()
    trending    = Anime.objects.filter(is_trending=True).order_by('-views')[:8]
    new_releases= Anime.objects.order_by('-created_at')[:8]
    premium     = Anime.objects.filter(is_premium=True).order_by('-rating')[:6]
    free_anime  = Anime.objects.filter(is_premium=False).order_by('-views')[:8]

    continue_watching = []
    if request.user.is_authenticated:
        history = WatchHistory.objects.filter(
            user=request.user, completed=False
        ).select_related('episode__anime')[:6]
        continue_watching = history

    context = {
        'featured':           featured,
        'trending':           trending,
        'new_releases':       new_releases,
        'premium_anime':      premium,
        'free_anime':         free_anime,
        'continue_watching':  continue_watching,
    }
    return render(request, 'anime/home.html', context)


# ─── BROWSE ──────────────────────────────────────────────────────────────────

def browse(request):
    qs     = Anime.objects.all()
    genre  = request.GET.get('genre', '')
    mood   = request.GET.get('mood', '')
    status = request.GET.get('status', '')
    query  = request.GET.get('q', '')
    sort   = request.GET.get('sort', '-created_at')

    if genre:  qs = qs.filter(genre=genre)
    if mood:   qs = qs.filter(mood=mood)
    if status: qs = qs.filter(status=status)
    if query:  qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query))

    allowed_sorts = ['-created_at','rating','-rating','-views','title']
    if sort in allowed_sorts:
        qs = qs.order_by(sort)

    from .models import GENRE_CHOICES, MOOD_CHOICES, STATUS_CHOICES
    context = {
        'anime_list':    qs,
        'genre_choices': GENRE_CHOICES,
        'mood_choices':  MOOD_CHOICES,
        'status_choices':STATUS_CHOICES,
        'current_genre': genre,
        'current_mood':  mood,
        'current_status':status,
        'query':         query,
        'sort':          sort,
    }
    return render(request, 'anime/browse.html', context)


# ─── DETAIL ──────────────────────────────────────────────────────────────────

def anime_detail(request, slug):
    anime    = get_object_or_404(Anime, slug=slug)
    episodes = anime.episodes.all()
    comments = anime.comments.select_related('user').order_by('-created_at')[:20]
    related  = Anime.objects.filter(genre=anime.genre).exclude(pk=anime.pk)[:6]

    # bump view count
    Anime.objects.filter(pk=anime.pk).update(views=anime.views + 1)

    in_watchlist = False
    if request.user.is_authenticated:
        in_watchlist = Watchlist.objects.filter(user=request.user, anime=anime).exists()

    context = {
        'anime':       anime,
        'episodes':    episodes,
        'comments':    comments,
        'related':     related,
        'in_watchlist':in_watchlist,
    }
    return render(request, 'anime/detail.html', context)


# ─── WATCH ───────────────────────────────────────────────────────────────────

@login_required
def watch_episode(request, slug, ep_num):
    anime   = get_object_or_404(Anime, slug=slug)
    episode = get_object_or_404(Episode, anime=anime, episode_number=ep_num)

    # Premium gate
    if anime.is_premium and not episode.is_free:
        profile = getattr(request.user, 'profile', None)
        if not (profile and profile.is_premium):
            messages.warning(request, "This is premium content. Please upgrade your plan.")
            return redirect('premium')

    # Save / update watch history
    history, _ = WatchHistory.objects.get_or_create(user=request.user, episode=episode)

    try:
        next_ep = Episode.objects.get(anime=anime, episode_number=ep_num + 1)
    except Episode.DoesNotExist:
        next_ep = None

    try:
        prev_ep = Episode.objects.get(anime=anime, episode_number=ep_num - 1)
    except Episode.DoesNotExist:
        prev_ep = None

    context = {
        'anime':   anime,
        'episode': episode,
        'history': history,
        'next_ep': next_ep,
        'prev_ep': prev_ep,
    }
    return render(request, 'anime/watch.html', context)


# ─── WATCHLIST ───────────────────────────────────────────────────────────────

@login_required
def my_watchlist(request):
    items = Watchlist.objects.filter(user=request.user).select_related('anime')
    return render(request, 'anime/watchlist.html', {'items': items})


@login_required
@require_POST
def toggle_watchlist(request, slug):
    anime = get_object_or_404(Anime, slug=slug)
    obj, created = Watchlist.objects.get_or_create(user=request.user, anime=anime)
    if not created:
        obj.delete()
        return JsonResponse({'status': 'removed'})
    return JsonResponse({'status': 'added'})


# ─── MOOD PICKER ─────────────────────────────────────────────────────────────

def mood_picker(request):
    mood = request.GET.get('mood', '')
    if mood:
        anime_list = Anime.objects.filter(mood=mood).order_by('-rating')
    else:
        anime_list = Anime.objects.none()
    from .models import MOOD_CHOICES
    return render(request, 'anime/mood.html', {
        'anime_list':  anime_list,
        'mood_choices':MOOD_CHOICES,
        'current_mood':mood,
    })


# ─── RANDOM PICKER ───────────────────────────────────────────────────────────

def random_anime(request):
    ids   = list(Anime.objects.values_list('id', flat=True))
    if ids:
        pk    = random.choice(ids)
        anime = Anime.objects.get(pk=pk)
        return redirect('anime_detail', slug=anime.slug)
    messages.info(request, "No anime available yet!")
    return redirect('home')


# ─── TRENDING ────────────────────────────────────────────────────────────────

def trending(request):
    anime_list = Anime.objects.order_by('-views')[:20]
    return render(request, 'anime/trending.html', {'anime_list': anime_list})


# ─── PREMIUM PAGE ────────────────────────────────────────────────────────────

def premium(request):
    return render(request, 'anime/premium.html')


# ─── COMMENT ─────────────────────────────────────────────────────────────────

@login_required
@require_POST
def post_comment(request, slug):
    anime = get_object_or_404(Anime, slug=slug)
    body  = request.POST.get('body', '').strip()
    if body:
        Comment.objects.create(user=request.user, anime=anime, body=body)
        messages.success(request, "Comment posted!")
    return redirect('anime_detail', slug=slug)


# ─── SEARCH ──────────────────────────────────────────────────────────────────

def search(request):
    q          = request.GET.get('q', '')
    anime_list = Anime.objects.filter(
        Q(title__icontains=q) | Q(description__icontains=q)
    ) if q else Anime.objects.none()
    return render(request, 'anime/search.html', {'anime_list': anime_list, 'query': q})


# ─── MY PROFILE ──────────────────────────────────────────────────────────────

@login_required
def my_profile(request):
    history   = WatchHistory.objects.filter(user=request.user).select_related('episode__anime')[:10]
    watchlist = Watchlist.objects.filter(user=request.user).select_related('anime')[:10]
    context = {'history': history, 'watchlist': watchlist}
    return render(request, 'anime/profile.html', context)

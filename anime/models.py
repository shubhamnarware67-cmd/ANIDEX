"""
AniDex - Anime Models
Developed by: Shubham Narware
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


GENRE_CHOICES = [
    ('action',       'Action'),
    ('adventure',    'Adventure'),
    ('comedy',       'Comedy'),
    ('drama',        'Drama'),
    ('fantasy',      'Fantasy'),
    ('horror',       'Horror'),
    ('mecha',        'Mecha'),
    ('mystery',      'Mystery'),
    ('psychological','Psychological'),
    ('romance',      'Romance'),
    ('sci-fi',       'Sci-Fi'),
    ('slice-of-life','Slice of Life'),
    ('sports',       'Sports'),
    ('supernatural', 'Supernatural'),
    ('thriller',     'Thriller'),
]

MOOD_CHOICES = [
    ('action',    'Action'),
    ('happy',     'Happy'),
    ('sad',       'Emotional'),
    ('adventure', 'Adventure'),
    ('thriller',  'Thriller'),
    ('romance',   'Romance'),
]

STATUS_CHOICES = [
    ('ongoing',   'Ongoing'),
    ('completed', 'Completed'),
    ('upcoming',  'Upcoming'),
]


class Anime(models.Model):
    title         = models.CharField(max_length=200)
    slug          = models.SlugField(max_length=200, unique=True, blank=True)
    description   = models.TextField()
    genre         = models.CharField(max_length=30, choices=GENRE_CHOICES, default='action')
    mood          = models.CharField(max_length=20, choices=MOOD_CHOICES, default='action')
    status        = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ongoing')
    total_episodes= models.PositiveIntegerField(default=12)
    rating        = models.DecimalField(max_digits=3, decimal_places=1, default=7.0)
    release_year  = models.PositiveIntegerField(default=2024)
    thumbnail     = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    trailer_url   = models.URLField(blank=True, null=True)
    is_premium    = models.BooleanField(default=False)
    is_trending   = models.BooleanField(default=False)
    is_featured   = models.BooleanField(default=False)
    views         = models.PositiveIntegerField(default=0)
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Anime'
        verbose_name_plural = 'Anime'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('anime_detail', kwargs={'slug': self.slug})


class Episode(models.Model):
    anime         = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name='episodes')
    episode_number= models.PositiveIntegerField()
    title         = models.CharField(max_length=200)
    description   = models.TextField(blank=True)
    video_file    = models.FileField(upload_to='videos/', blank=True, null=True)
    video_url     = models.URLField(blank=True, null=True,
                        help_text="Paste an embed URL (YouTube / Drive)")
    duration      = models.PositiveIntegerField(default=24, help_text="Duration in minutes")
    thumbnail     = models.ImageField(upload_to='ep_thumbs/', blank=True, null=True)
    is_free       = models.BooleanField(default=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['episode_number']
        unique_together = ('anime', 'episode_number')

    def __str__(self):
        return f"{self.anime.title} — EP {self.episode_number}: {self.title}"


class WatchHistory(models.Model):
    user          = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watch_history')
    episode       = models.ForeignKey(Episode, on_delete=models.CASCADE)
    progress      = models.PositiveIntegerField(default=0, help_text="Progress in seconds")
    completed     = models.BooleanField(default=False)
    last_watched  = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'episode')
        ordering = ['-last_watched']

    def __str__(self):
        return f"{self.user.username} → {self.episode}"

    @property
    def progress_percent(self):
        duration_secs = self.episode.duration * 60
        if duration_secs == 0:
            return 0
        return min(int((self.progress / duration_secs) * 100), 100)


class Watchlist(models.Model):
    user      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watchlist')
    anime     = models.ForeignKey(Anime, on_delete=models.CASCADE)
    added_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'anime')
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} → {self.anime.title}"


class Comment(models.Model):
    user      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    anime     = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name='comments')
    episode   = models.ForeignKey(Episode, on_delete=models.CASCADE,
                    related_name='comments', blank=True, null=True)
    body      = models.TextField()
    created_at= models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} on {self.anime.title}"


class UserProfile(models.Model):
    user          = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar        = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio           = models.TextField(blank=True)
    is_premium    = models.BooleanField(default=False)
    premium_expiry= models.DateField(blank=True, null=True)
    total_watched = models.PositiveIntegerField(default=0)
    created_at    = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

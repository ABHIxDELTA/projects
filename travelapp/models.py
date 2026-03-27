from django.db import models
from django.utils.timezone import now


class travelregistration(models.Model):
    name = models.CharField(max_length=30)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=25)
    username = models.CharField(max_length=30, unique=True, null=True, blank=True)
    bio = models.TextField(null=True, blank=True)
    profile_image = models.ImageField(upload_to='profile_images/', null=True, blank=True)
    cover_image = models.ImageField(upload_to='cover_images/', null=True, blank=True)
    followers = models.ManyToManyField(
    'self',
    symmetrical=False,
    related_name='following',
    blank=True
)

    def __str__(self):
        return self.name


class travelpost(models.Model):
    author = models.ForeignKey(travelregistration, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    description = models.TextField()
    location_name = models.CharField(max_length=100, null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    image = models.ImageField(upload_to='post_images/', null=True, blank=True)
    created_at = models.DateTimeField(default=now)
    likes = models.ManyToManyField('travelregistration', related_name='liked_posts', blank=True)

    def __str__(self):
        return self.title
    
    
    
class Comment(models.Model):
    post = models.ForeignKey(travelpost, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(travelregistration, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name} - {self.post.title}"


class Notification(models.Model):
    user = models.ForeignKey(travelregistration, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.name}"
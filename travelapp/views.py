from urllib import request

from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from .models import travelregistration, travelpost, Comment
from django.http import JsonResponse, HttpResponse
from django.shortcuts import redirect, render
from .models import Notification
from django.db.models import Q



def success(request):
    return render(request, 'intro2.html')


def home(request):
    if request.method == 'POST':
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        username = request.POST.get("username")

        if travelregistration.objects.filter(email=email).exists():
            return HttpResponse("Email already used")

        if username and travelregistration.objects.filter(username=username).exists():
            return HttpResponse("Username already used")

        travelregistration.objects.create(
            name=name,
            email=email,
            password=password,
            username=username
        )
        return redirect('success')

    return render(request, 'login_regpage.html')


def login(request):
    if request.method == 'POST':
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = travelregistration.objects.filter(email=email, password=password).first()

        if user:
            request.session["user_id"] = user.id
            request.session["username"] = user.name
            return redirect('mainmenu')
        else:
            return HttpResponse("Invalid email or password")

    return render(request, "login_regpage.html")


def logout(request):
    request.session.flush()
    return redirect('login')


def mainmenu(request):
    return render(request, 'gallery.html')

def postss(request):
    query = request.GET.get('q', '').strip()

    if query:
        posts = travelpost.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location_name__icontains=query)
        ).order_by('-id')
    else:
        posts = travelpost.objects.all().order_by('-id')

    return render(request, 'postss.html', {
        'posts': posts,
        'query': query
    })
    
    
def intro(request): 
    user_id = request.session.get("user_id")
    user = None

    if user_id:
        user = travelregistration.objects.filter(id=user_id).first()

    return render(request, 'intro.html', {'user': user})


def profile(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect('login')

    user = travelregistration.objects.filter(id=user_id).first()
    posts = travelpost.objects.filter(author=user).order_by('-created_at')

    return render(request, 'profile.html', {
        'user': user,
        'posts': posts
    })


def edit_profile(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect('login')

    user = travelregistration.objects.filter(id=user_id).first()

    if request.method == "POST":
        name = request.POST.get("name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        bio = request.POST.get("bio")
        
        
        if request.FILES.get("cover_image"):
         user.cover_image = request.FILES.get("cover_image")

        # check email duplicate
        email_exists = travelregistration.objects.filter(email=email).exclude(id=user.id).exists()
        if email_exists:
            return HttpResponse("Email already used by another account")

        # check username duplicate
        if username:
            username_exists = travelregistration.objects.filter(username=username).exclude(id=user.id).exists()
            if username_exists:
                return HttpResponse("Username already used by another account")

        user.name = name
        user.username = username
        user.email = email
        user.bio = bio

        if request.FILES.get("profile_image"):
            user.profile_image = request.FILES.get("profile_image")

        user.save()
        return redirect('profile')

    return render(request, 'editprofile.html', {'user': user})


def postyours(request):
    return render(request, 'postyours.html')


def slideshow(request):
    return render(request, 'slideshow.html')


def map_view(request):
    posts = travelpost.objects.all().order_by('-created_at')
    return render(request, 'map.html', {'posts': posts})


def createpost(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect('login')

    user = travelregistration.objects.filter(id=user_id).first()

    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        location_name = request.POST.get("location_name")
        latitude = request.POST.get("latitude")
        longitude = request.POST.get("longitude")
        image = request.FILES.get("image")

        travelpost.objects.create(
            author=user,
            title=title,
            description=description,
            location_name=location_name,
            latitude=latitude,
            longitude=longitude,
            image=image
        )

        return redirect('map')

    lat = request.GET.get('lat')
    lng = request.GET.get('lng')

    return render(request, 'createpost.html', {
        'lat': lat,
        'lng': lng
    })


def get_posts(request):
    posts = travelpost.objects.all().order_by('-created_at')

    data = []
    for post in posts:
        data.append({
            'id': post.id,
            'title': post.title,
            'description': post.description,
            'location_name': post.location_name,
            'latitude': post.latitude,
            'longitude': post.longitude,
            'image_url': post.image.url if post.image else '',
            'created_at': post.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'author': post.author.name
        })

    return JsonResponse({'posts': data})

def post_detail(request, id):
    post = travelpost.objects.filter(id=id).first()

    if not post:
        return HttpResponse("Post not found")

    if request.method == "POST":
        user_id = request.session.get("user_id")

        if user_id:
            user = travelregistration.objects.get(id=user_id)
            text = request.POST.get("comment")

            if text:
                    Comment.objects.create(
                    post=post,
                    user=user,
                    text=text
                )

        return redirect('post_detail', id=id)

    comments = post.comments.all().order_by('-created_at')

    
    if text:
        Comment.objects.create(
            post=post,
            user=user,
            text=text
        )

    if post.author != user:
        Notification.objects.create(
            user=post.author,
            message=f"{user.name} commented on your post"
        )
        return render(request, 'post_detail.html', {
        'post': post,
        'comments': comments
    })

def delete_post(request, id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect('login')
    post = travelpost.objects.filter(id=id).first()
    if not post:
        return HttpResponse("Post not found")
    if post.author.id != user_id:
        return HttpResponse("You are not allowed to delete this post")
    if request.method == "POST":
        post.delete()
        return redirect('profile')
    return redirect('profile')


def edit_post(request, id):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect('login')

    post = travelpost.objects.filter(id=id).first()

    if not post:
        return HttpResponse("Post not found")

    if post.author.id != user_id:
        return HttpResponse("You are not allowed to edit this post")

    if request.method == "POST":
        post.title = request.POST.get("title")
        post.description = request.POST.get("description")
        post.location_name = request.POST.get("location_name")

        latitude = request.POST.get("latitude")
        longitude = request.POST.get("longitude")

        if latitude:
            post.latitude = latitude
        if longitude:
            post.longitude = longitude

        if request.FILES.get("image"):
            post.image = request.FILES.get("image")

        post.save()
        return redirect('profile')

    return render(request, 'editpost.html', {'post': post})


def toggle_like(request, id):
    if request.method != "POST":
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    user_id = request.session.get("user_id")

    if not user_id:
        return JsonResponse({'error': 'Login required'}, status=403)

    user = travelregistration.objects.filter(id=user_id).first()
    post = travelpost.objects.filter(id=id).first()

    if not user:
        return JsonResponse({'error': 'User not found'}, status=404)

    if not post:
        return JsonResponse({'error': 'Post not found'}, status=404)

    if user in post.likes.all():
        post.likes.remove(user)
        liked = False
    else:
        post.likes.add(user)
        liked = True

    
    if user in post.likes.all():
        post.likes.remove(user)
        liked = False
    else:
        post.likes.add(user)
        liked = True

        if post.author != user:
            Notification.objects.create(
                user=post.author,
                message=f"{user.name} liked your post '{post.title}'"
            )
            return JsonResponse({
        'liked': liked,
    'likes_count': post.likes.count()
})
    
def user_profile(request, id):
    profile_user = travelregistration.objects.filter(id=id).first()

    if not profile_user:
        return HttpResponse("User not found")

    posts = travelpost.objects.filter(author=profile_user).order_by('-created_at')

    current_user_id = request.session.get("user_id")
    is_following = False

    if current_user_id:
        current_user = travelregistration.objects.filter(id=current_user_id).first()
        if current_user and current_user in profile_user.followers.all():
            is_following = True

    return render(request, 'user_profile.html', {
        'profile_user': profile_user,
        'posts': posts,
        'is_following': is_following
    })
    
def delete_comment(request, id):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect('login')

    comment = Comment.objects.filter(id=id).first()

    if not comment:
        return HttpResponse("Comment not found")

    if comment.user.id != user_id:
        return HttpResponse("You are not allowed to delete this comment")

    post_id = comment.post.id

    if request.method == "POST":
        comment.delete()
        return redirect('post_detail', id=post_id)

    return redirect('post_detail', id=post_id)



def toggle_follow(request, id):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect('login')

    current_user = travelregistration.objects.filter(id=user_id).first()
    target_user = travelregistration.objects.filter(id=id).first()

    if not current_user or not target_user:
        return HttpResponse("User not found")

    if current_user.id == target_user.id:
        return HttpResponse("You cannot follow yourself")

    if current_user in target_user.followers.all():
        target_user.followers.remove(current_user)
    else:
        target_user.followers.add(current_user)

        return redirect('user_profile', id=id)
    if current_user in target_user.followers.all():
        target_user.followers.remove(current_user)
    else:
        target_user.followers.add(current_user)

        Notification.objects.create(
            user=target_user,
            message=f"{current_user.name} started following you"
        )
def notifications(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect('login')

    user = travelregistration.objects.get(id=user_id)

    notifications = user.notifications.all().order_by('-created_at')

    return render(request, 'notifications.html', {
        'notifications': notifications
    })
    
    
    
def map_page(request):
    posts = travelpost.objects.exclude(latitude__isnull=True).exclude(longitude__isnull=True)
    data = []
    for post in posts:
        data.append({
            'id': post.id,
            'title': post.title,
            'description': post.description,
            'location_name': post.location_name,
            'latitude': float(post.latitude),
            'longitude': float(post.longitude),
        })

    return render(request, 'map.html', {'posts_json': data})


def search_posts_api(request):
    query = request.GET.get('q', '').strip()

    posts = travelpost.objects.exclude(latitude__isnull=True).exclude(longitude__isnull=True)

    if query:
        posts = posts.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location_name__icontains=query)
        )
    data = []
    for post in posts:
        data.append({
            'id': post.id,
            'title': post.title,
            'description': post.description,
            'location_name': post.location_name,
            'latitude': float(post.latitude),
            'longitude': float(post.longitude),
        })

    return JsonResponse({'results': data})
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q

from .forms import RegisterForm, LostItemForm, FoundItemForm, ClaimRequestForm
from .models import LostItem, FoundItem, ClaimRequest, Category


def home(request):
    query = request.GET.get('q')
    category_id = request.GET.get('category')

    lost_items = LostItem.objects.all().order_by('-created_at')
    found_items = FoundItem.objects.all().order_by('-created_at')
    categories = Category.objects.all()

    if query:
        lost_items = lost_items.filter(title__icontains=query)
        found_items = found_items.filter(title__icontains=query)

    if category_id:
        lost_items = lost_items.filter(category_id=category_id)
        found_items = found_items.filter(category_id=category_id)

    return render(request, 'home.html', {
        'lost_items': lost_items,
        'found_items': found_items,
        'query': query,
        'categories': categories,
    })


def register_view(request):
    form = RegisterForm()

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            return redirect('login')

    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'login.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def add_lost_item(request):
    form = LostItemForm()

    if request.method == 'POST':
        form = LostItemForm(request.POST, request.FILES)
        if form.is_valid():
            lost = form.save(commit=False)
            lost.user = request.user
            lost.save()
            return redirect('home')

    return render(request, 'add_lost_item.html', {'form': form})


@login_required
def add_found_item(request):
    form = FoundItemForm()

    if request.method == 'POST':
        form = FoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            found = form.save(commit=False)
            found.user = request.user
            found.save()
            return redirect('home')

    return render(request, 'add_found_item.html', {'form': form})


@login_required
def claim_item(request, id):
    # FoundItem use hoga — koi found item dekhe aur claim kare ke "yeh mera hai"
    item = get_object_or_404(FoundItem, id=id)
    form = ClaimRequestForm()

    if request.method == 'POST':
        form = ClaimRequestForm(request.POST)
        if form.is_valid():
            claim = form.save(commit=False)
            claim.item = item
            claim.user = request.user
            claim.save()
            return redirect('home')

    return render(request, 'claim_item.html', {
        'form': form,
        'item': item,
    })
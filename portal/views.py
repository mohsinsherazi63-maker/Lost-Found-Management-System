from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from .forms import RegisterForm, LostItemForm, FoundItemForm, ClaimRequestForm
from .models import LostItem, FoundItem, ClaimRequest, Category


def home(request):
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')

    lost_items = LostItem.objects.all().order_by('-created_at')
    found_items = FoundItem.objects.all().order_by('-created_at')
    categories = Category.objects.all()

    if query:
        lost_items = lost_items.filter(title__icontains=query)
        found_items = found_items.filter(title__icontains=query)

    selected_category = None
    if category_id:
        try:
            selected_category = int(category_id)
            lost_items = lost_items.filter(category_id=selected_category)
            found_items = found_items.filter(category_id=selected_category)
        except (ValueError, TypeError):
            pass

    return render(request, 'home.html', {
        'lost_items': lost_items,
        'found_items': found_items,
        'query': query,
        'categories': categories,
        'selected_category': selected_category,
    })


def register_view(request):
    form = RegisterForm()

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            # FIX: username already exists check
            username = form.cleaned_data['username']
            if User.objects.filter(username=username).exists():
                form.add_error('username', 'Yeh username already exist karta hai.')
            else:
                user = form.save(commit=False)
                user.set_password(form.cleaned_data['password'])
                user.save()
                messages.success(request, 'Account ban gaya! Ab login karein.')
                return redirect('login')

    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'login.html', {
                'error': 'Username ya password galat hai.'
            })

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def add_lost_item(request):
    form = LostItemForm()

    if request.method == 'POST':
        # FIX: request.FILES pass karna zaroori tha
        form = LostItemForm(request.POST, request.FILES)
        if form.is_valid():
            lost = form.save(commit=False)
            lost.user = request.user
            lost.save()
            messages.success(request, 'Lost item report ho gaya!')
            return redirect('home')

    return render(request, 'add_lost_item.html', {'form': form})


@login_required
def add_found_item(request):
    form = FoundItemForm()

    if request.method == 'POST':
        # FIX: request.FILES pass karna zaroori tha
        form = FoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            found = form.save(commit=False)
            found.user = request.user
            found.save()
            messages.success(request, 'Found item add ho gaya!')
            return redirect('home')

    return render(request, 'add_found_item.html', {'form': form})


@login_required
def claim_item(request, id):
    item = get_object_or_404(FoundItem, id=id)

    # FIX: apna item claim na kar sake
    if item.user == request.user:
        messages.error(request, 'Tum apna khud ka item claim nahi kar sakte.')
        return redirect('home')

    # FIX: duplicate claim check
    already_claimed = ClaimRequest.objects.filter(item=item, user=request.user).exists()
    if already_claimed:
        messages.warning(request, 'Tum ne pehle se is item ka claim request bheja hua hai.')
        return redirect('home')

    form = ClaimRequestForm()

    if request.method == 'POST':
        form = ClaimRequestForm(request.POST)
        if form.is_valid():
            claim = form.save(commit=False)
            claim.item = item
            claim.user = request.user
            claim.save()
            messages.success(request, 'Claim request bhej di gayi!')
            return redirect('home')

    return render(request, 'claim_item.html', {
        'form': form,
        'item': item,
    })


# NAYA VIEW: apne claims dekhna
@login_required
def my_claims(request):
    claims = ClaimRequest.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_claims.html', {'claims': claims})


# NAYA VIEW: apni posted items dekhna
@login_required
def my_items(request):
    lost_items = LostItem.objects.filter(user=request.user).order_by('-created_at')
    found_items = FoundItem.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_items.html', {
        'lost_items': lost_items,
        'found_items': found_items,
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.utils import timezone


from .models import Book, BorrowRecord, Wishlist, Review


def home(request):
    query = request.GET.get('q', '')

    books = Book.objects.all()

    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(category__icontains=query)
        )

    return render(request, 'books/home.html', {
        'books': books,
        'query': query
    })


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'books/register.html', {'form': form})


@login_required
def borrow_book(request, book_id):
    if request.method != 'POST':
        return redirect('home')

    with transaction.atomic():
        book = get_object_or_404(
            Book.objects.select_for_update(), id=book_id
        )

        already_borrowed = BorrowRecord.objects.filter(
            user=request.user,
            book=book,
            is_returned=False
        ).exists()

        if already_borrowed:
            messages.warning(request, 'You already borrowed this book.')

        elif book.available_copies > 0:
            book.available_copies -= 1
            book.save()

            BorrowRecord.objects.create(
                user=request.user,
                book=book
            )

            messages.success(request, 'Book borrowed successfully!')

        else:
            messages.error(request, 'Sorry! This book is not available.')

    return redirect('home')


@login_required
def borrowed_books(request):
    records = BorrowRecord.objects.filter(
        user=request.user
    ).select_related('book').order_by('-borrowed_at')

    return render(request, 'books/borrowed.html', {
        'records': records
    })


@login_required
def return_book(request, record_id):
    if request.method != 'POST':
        return redirect('borrowed')

    with transaction.atomic():
        record = get_object_or_404(
            BorrowRecord.objects.select_for_update(),
            id=record_id,
            user=request.user,
            is_returned=False
        )

        book = Book.objects.select_for_update().get(id=record.book_id)

        record.is_returned = True
        record.returned_at = timezone.now()
        record.save()

        book.available_copies += 1
        book.save()

    messages.success(request, 'Book returned successfully!')
    return redirect('borrowed')


def user_logout(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')
@login_required
def dashboard(request):
    records = BorrowRecord.objects.filter(user=request.user)

    context = {
        'total_borrowed': records.count(),
        'currently_borrowed': records.filter(
            is_returned=False
        ).count(),
        'returned_books': records.filter(
            is_returned=True
        ).count(),
        'overdue_books': [
            record for record in records
            if record.is_overdue
        ],
    }

    return render(request, 'books/dashboard.html', context)
@login_required
def add_wishlist(request, book_id):
    if request.method == 'POST':
        book = get_object_or_404(Book, id=book_id)

        Wishlist.objects.get_or_create(
            user=request.user,
            book=book
        )

        messages.success(request, 'Added to wishlist!')

    return redirect('home')


@login_required
def wishlist(request):
    items = Wishlist.objects.filter(
        user=request.user
    ).select_related('book')

    return render(request, 'books/wishlist.html', {
        'items': items
    })


@login_required
def remove_wishlist(request, book_id):
    if request.method == 'POST':
        Wishlist.objects.filter(
            user=request.user,
            book_id=book_id
        ).delete()

        messages.success(request, 'Removed from wishlist!')

    return redirect('wishlist')
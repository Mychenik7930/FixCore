from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Review


def reviews_list(request):
    qs = Review.objects.all().order_by('-created_at')
    return render(request, 'reviews/reviews_list.html', { 'reviews': qs })


@login_required
def create_review(request):
    if request.method == 'POST':
        name = request.POST.get('name', '')
        rating = request.POST.get('rating', 5)
        text = request.POST.get('text', '')
        
        if not name or not text:
            return JsonResponse({'error': 'Заполните все поля'}, status=400)
        
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                rating = 5
        except:
            rating = 5
        
        review = Review.objects.create(
            user=request.user,
            name=name,
            rating=rating,
            text=text
        )
        
        return JsonResponse({
            'ok': True,
            'message': 'Отзыв добавлен'
        })
    
    return JsonResponse({'error': 'Неверный метод'}, status=405)


@login_required
@require_http_methods(["GET", "POST"])
def edit_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        rating = request.POST.get('rating', 5)
        text = request.POST.get('text', '').strip()
        
        if not name or not text:
            return JsonResponse({'error': 'Заполните все поля'}, status=400)
        
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                rating = 5
        except:
            rating = 5
        
        review.name = name
        review.rating = rating
        review.text = text
        review.save()
        
        return JsonResponse({
            'ok': True,
            'message': 'Отзыв обновлен'
        })
    
    # GET request - return review data
    return JsonResponse({
        'ok': True,
        'review': {
            'id': review.id,
            'name': review.name,
            'rating': review.rating,
            'text': review.text
        }
    })


@login_required
@require_http_methods(["POST"])
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    review.delete()
    
    return JsonResponse({
        'ok': True,
        'message': 'Отзыв удален'
    })

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .algorithms import RecommendationService


@login_required
def recommendation_list(request):
    """推荐商品列表"""
    service = RecommendationService()
    recommendations = service.get_recommendations(request.user.id, top_k=10)
    
    context = {
        'recommendations': recommendations,
    }
    return render(request, 'recommendation/list.html', context)





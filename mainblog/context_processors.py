from .models import Category

def categories_processor(request):
    cats = Category.objects.all()  
    return {'cats': cats}
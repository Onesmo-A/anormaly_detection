from django.shortcuts import render

# Create your views here.
def index(view):
    return render(view, 'feed/index.html')
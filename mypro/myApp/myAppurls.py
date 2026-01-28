from django.urls import path
from .views import DeleteView, ExceptionView, HomeView, CreateView, EditView, pagenotfoundView

urlpatterns = [
    # Define your app-specific URL patterns here,
    path('', HomeView.as_view(), name='home'),
    path('home/', HomeView.as_view(), name='home'), 
    path('create/', CreateView.as_view(), name='create'),
    path('edit/<int:EmpID>/', EditView.as_view(), name='edit'),
    path('delete/<int:EmpID>/', DeleteView.as_view(), name='delete'),
    path('exception/<str:exception>/', ExceptionView.as_view(), name='exception'),
    path('pagenotfound/<str:exception>/', pagenotfoundView.as_view(), name='pagenotfound'),
]



from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import TaskList, TaskCreate, TaskUpdate, DeleteView, CustomLoginView, TaskAnalytics

urlpatterns = [
    
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('', TaskList.as_view(), name='tasks'),
    # ... existing urls ...
    path('task-create/', TaskCreate.as_view(), name='task-create'),
    path('task-update/<int:pk>/', TaskUpdate.as_view(), name='task-update'),
    path('task-delete/<int:pk>/', DeleteView.as_view(), name='task-delete'),
    path('analytics/', TaskAnalytics.as_view(), name='analytics'),
]
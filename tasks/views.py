from django.shortcuts import render,redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, TemplateView
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from .models import Task
from django.views.generic.edit import CreateView, UpdateView, DeleteView, FormView
from django.urls import reverse_lazy
from .forms import TaskForm
from django.views.generic.edit import UpdateView, DeleteView # Add these imports
from django.db.models import Q, Count

import json
import matplotlib.pyplot as plt
import io
import urllib, base64

class TaskCreate(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('tasks')
    
    def form_valid(self, form):
        # Automatically assign the logged-in user to the task
        form.instance.user = self.request.user
        return super(TaskCreate, self).form_valid(form)

class TaskUpdate(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm # Uses the same form we made before
    success_url = reverse_lazy('tasks')
    template_name = 'tasks/task_form.html' # We can reuse the same template!     

class TaskDelete(LoginRequiredMixin, DeleteView):
    model = Task
    context_object_name = 'task'
    success_url = reverse_lazy('tasks')
    template_name = 'tasks/task_confirm_delete.html'   

# Create your views here.
class CustomLoginView(LoginView):
    template_name = 'tasks/login.html'
    fields = '__all__'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('tasks')
    
class TaskList(LoginRequiredMixin, ListView):
    model = Task
    context_object_name = 'tasks'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 1. Filter by user
        context['tasks'] = context['tasks'].filter(user=self.request.user)
        
        # 2. Search Logic
        search_input = self.request.GET.get('search-area') or ''
        if search_input:
            context['tasks'] = context['tasks'].filter(
                Q(title__icontains=search_input) | 
                Q(description__icontains=search_input)
            )
        
        # 3. Passing variables
        context['search_input'] = search_input
        context['count'] = context['tasks'].filter(complete=False).count()
        context['high_priority_count'] = context['tasks'].filter(priority='High', complete=False).count()
        
        # --- ADD THIS LINE BELOW ---
        # This groups your tasks by priority and counts them for the "Data Insights" list
        context['priority_summary'] = context['tasks'].values('priority').annotate(total=Count('priority'))
        # ---------------------------

        user_tasks = Task.objects.filter(user=self.request.user)
        context['chart'] = get_status_chart(user_tasks)
        
        return context    

class TaskAnalytics(LoginRequiredMixin, TemplateView):
    tmodel = Task
    template_name = 'tasks/analytics.html'
    context_object_name = 'tasks'
    
 
    
class TaskDetail(DetailView):
    model = Task
    template_name = 'tasks/task_detail.html'
    context_object_name = 'task'

def get_status_chart(user_tasks):
    # Data aggregation
    completed = user_tasks.filter(complete=True).count()
    pending = user_tasks.filter(complete=False).count()
    
    if completed == 0 and pending == 0:
        return None

    # Create the plot
    fig, ax = plt.subplots(figsize=(4, 4))
    colors = ['#28a745', '#ffc107']
    ax.pie([completed, pending], labels=['Done', 'Pending'], autopct='%1.1f%%', colors=colors, startangle=90)
    ax.axis('equal') 

    # Save plot to a string buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    string = base64.b64encode(buf.read())
    uri = 'data:image/png;base64,' + urllib.parse.quote(string)
    plt.close()
    return uri
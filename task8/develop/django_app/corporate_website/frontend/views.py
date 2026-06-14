from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from auth_service.forms import LoginForm 
from django.contrib.auth import login, authenticate


@login_required
def chat(request):
    return render(request, "chat.html")



@login_required
def dashboard(request):
    return render(request, "dashboard.html")



@login_required
def documents(request):
    return render(request, "documents.html")




def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)    
                return redirect('dashboard')
    else:
        form = LoginForm()

    context = {
        'form': form
    }
    return render(request, "login.html", context)


@login_required
def tasks(request):
    return render(request, "tasks.html")


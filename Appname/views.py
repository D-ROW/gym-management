from django.shortcuts import render
from django.http import HttpResponse
from .models import *

from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import *
from .forms import *
from django.contrib.auth import authenticate,login,logout,update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm,PasswordChangeForm
from django.contrib.auth.decorators import login_required  

from django.contrib.auth import authenticate,login,logout,update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm,PasswordChangeForm
from django.contrib.auth.decorators import login_required
import razorpay



# Create your views here.

def contact(request):
         if request.method == "POST":
            Email = request.POST.get('EMAIL')     
            Name = request.POST.get('NAME')     
            Number= request.POST.get('NUMBER')     
            Message = request.POST.get('MESSAGE')     
            ConTactFoRm = ContactForm (name=Name,email=Email,phone_no=Number,message=Message)
            ConTactFoRm.save()
         return render(request,"contact.html")

def index(request):
    return render(request,'index.html')

def trainer(request):
    gym = Trainer.objects.all()
    data = {
         'TRN' : gym,
    } 
    return render(request,'trainer.html',data)

def why(request):
    gym = Why.objects.all()
    data = {
         'Gym' : gym,
    }
    return render(request,'why.html',data)

  
def login_user(request):
    if request.method == 'POST':
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            # Redirect to a success page.
            return redirect('profile')
        else:
            # Return an 'invalid login' error message.
            messages.success(request, ("Invalid Login, Try Again."))
            return redirect('login')
    
    else:
        return render(request,'login.html', {})
    
@login_required
def logout_user(request):
    logout(request)
    messages.success(request, ("Logout Successfull !!"))
    return redirect('index.html')

def register_user(request):
    if request.method == 'POST':
        form = RegisterUserForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']
            user = authenticate(username=username,password=password)
            login(request, user)
            messages.success(request, ("Registration Successfull !!"))
            return redirect('profile')
    else:
        form = RegisterUserForm()
    return render(request,'register.html', {'form':form,})


@login_required
def profile_user(request):
    return render(request,'profile.html')

@login_required
def edit_profile(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=user_profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserProfileForm(instance=user_profile)

    return render(request, 'editprofile.html', {'form': form})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # To keep the user logged in
            return redirect('profile')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'changepassword.html',{'form': form})

def booki(request): 
   error_message = None        
   if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        modelselection = request.POST.get('modelselection')
        amount = request.POST.get('amount')
        message = request.POST.get('message')
        client = razorpay.Client(
                auth=('rzp_test_VQhEfe2NCXbbwI', '2ibreCYL78DA3kjOhobCvz0f'))

        razorpay_payment = client.order.create(
                dict(amount=(int(amount)*100), currency='INR'))

        order_id = razorpay_payment['id']

        booking= Book.objects.create(
            name=name,
            phone=phone,
            email = email,
            modelselection = modelselection,
            amount = amount,
            message =message,
            order_id = order_id

        )
        booking.save()
        razorpay_payment['name'] = name
        razorpay_payment['amount']= amount 
        razorpay_payment['order_id'] = order_id
        form = Book(request.POST or None)
        return render(request, 'payment.html', {'razorpay_payment': razorpay_payment})
   form = Book()
   return render(request,'payment.html', {'form': form, 'error_message':error_message})

def success(request):
    response = request.POST
    params_dict = {
        'razorpay_order_id': response['razorpay_order_id'],
        'razorpay_payment_id': response['razorpay_payment_id'],
        'razorpay_signature': response['razorpay_signature'],
    }

    client = razorpay.Client(
        auth=('rzp_test_VQhEfe2NCXbbwI', '2ibreCYL78DA3kjOhobCvz0f'))

    try:
        status = client.utility.verify_payment_signature(params_dict)
        razorpay_save = Book.objects.get(
            order_id=response['razorpay_order_id'])
        razorpay_save.razorpay_payment_id = response['razorpay_payment_id']
        razorpay_save.paid = True
        razorpay_save.save()
        
        
    except Exception as e:
        # Handle exceptions, for example, logging the error
        print(f"Error occurred: {str(e)}")
    return render(request, 'success.html', {'status': False})
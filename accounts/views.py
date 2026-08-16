from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages
from django.utils.translation import gettext as _
from django.contrib.auth.decorators import login_required
from .forms import EditProfileForm, ProfileForm, CustomPasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .models import Profile
from django.contrib.auth.models import User

def signup(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        bio = request.POST.get('bio')
        avatar = request.FILES.get('avatar')  # عکس پروفایل
        
        # اعتبارسنجی
        errors = []
        
        if not first_name:
            errors.append('❌ لطفاً نام خود را وارد کنید.')
        
        if not last_name:
            errors.append('❌ لطفاً نام خانوادگی خود را وارد کنید.')
        
        if not username or len(username) < 3:
            errors.append('❌ نام کاربری باید حداقل ۳ کاراکتر باشد.')
        
        if User.objects.filter(username=username).exists():
            errors.append('❌ این نام کاربری قبلاً ثبت شده است.')
        
        if not email:
            errors.append('❌ لطفاً ایمیل خود را وارد کنید.')
        
        if password1 != password2:
            errors.append('❌ رمز عبور و تکرار آن مطابقت ندارند!')
        
        if len(password1) < 8:
            errors.append('❌ رمز عبور باید حداقل ۸ کاراکتر باشد!')
        
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'registration/signup.html')
        
        # ایجاد کاربر
        user = User.objects.create_user(
            username=username,
            password=password1,
            first_name=first_name,
            last_name=last_name,
            email=email
        )
        
        # ذخیره پروفایل
        try:
            profile = Profile.objects.get(user=user)
            profile.bio = bio
            if avatar:
                profile.avatar = avatar
            profile.save()
        except Profile.DoesNotExist:
            profile = Profile.objects.create(
                user=user,
                bio=bio,
                avatar=avatar if avatar else None
            )
        
        # لاگین خودکار
        login(request, user)
        messages.success(request, f'✅ ثبت نام با موفقیت انجام شد! خوش آمدید {first_name} {last_name}')
        return redirect('recipe_list')
    
    return render(request, 'registration/signup.html')

@login_required
def edit_profile(request):
    # گرفتن پروفایل کاربر
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = EditProfileForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, '✅ اطلاعات پروفایل با موفقیت به‌روزرسانی شد.')
            return redirect('profile', username=request.user.username)
        else:
            messages.error(request, '❌ لطفاً اطلاعات را به درستی وارد کنید.')
    else:
        user_form = EditProfileForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)
    
    return render(request, 'accounts/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })

@login_required
def change_password(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # مهم: کاربر رو لاگین نگه دار
            messages.success(request, '✅ رمز عبور با موفقیت تغییر کرد.')
            return redirect('profile', username=request.user.username)
        else:
            for error in form.errors.values():
                messages.error(request, f'❌ {error}')
    else:
        form = CustomPasswordChangeForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})
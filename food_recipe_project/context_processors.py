# food_recipe_project/context_processors.py
from accounts.models import Profile

def profile_processor(request):
    """
    این تابع پروفایل کاربر رو به همه تمپلیت‌ها می‌فرسته
    تا بتونیم توی هر صفحه‌ای به اطلاعات پروفایل دسترسی داشته باشیم
    """
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
        except Profile.DoesNotExist:
            profile = None
        return {'user_profile': profile}
    return {'user_profile': None}

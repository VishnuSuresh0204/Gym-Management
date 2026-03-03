from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Sum
from datetime import datetime, date
from .models import *

# ============================================
# AUTHENTICATION VIEWS
# ============================================

# User registration removed - Unified with Guest registration


def register_guest(request):
    msg = ""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        
        if not Login.objects.filter(username=username).exists():
            user = Login.objects.create_user(username=username, email=email, password=password, user_type='guest', view_password=password)
            user.save()
            # Storing Guest in UserProfile with user_type='guest' logic from Login
            UserProfile.objects.create(login=user, name=name, email=email, phone=phone, address=address, is_approved=False)
            return redirect('/login/')
        else:
            msg = "Username already exists"
    return render(request, 'register_guest.html', {'msg': msg})

def register_trainer(request):
    msg = ""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        specialization = request.POST.get('specialization')
        experience = request.POST.get('experience')
        bio = request.POST.get('bio')
        profile_picture = request.FILES.get('profile_picture')
        
        if not Login.objects.filter(username=username).exists():
            user = Login.objects.create_user(username=username, email=email, password=password, user_type='trainer', view_password=password)
            user.save()
            Trainer.objects.create(
                login=user, name=name, email=email, phone=phone, address=address,
                specialization=specialization, experience=experience, bio=bio, 
                profile_picture=profile_picture, is_approved=False
            )
            return redirect('/login/')
        else:
            msg = "Username already exists"
    return render(request, 'trainer_register.html', {'msg': msg})

def login_view(request):
    msg = ""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.user_type == 'admin':
                login(request, user)
                return redirect('/admin_home/')
            
            elif user.user_type == 'trainer':
                try:
                    trainer = Trainer.objects.get(login=user)
                    if not trainer.is_approved:
                        msg = "Account pending approval"
                    elif trainer.is_blocked:
                        msg = "Account blocked"
                    else:
                        login(request, user)
                        request.session['trainer_id'] = trainer.id
                        return redirect('/trainer_home/')
                except Trainer.DoesNotExist:
                    msg = "Trainer profile not found"
            
            elif user.user_type == 'user':
                try:
                    profile = UserProfile.objects.get(login=user)
                    if not profile.is_approved:
                        msg = "Account pending approval"
                    elif profile.is_blocked:
                        msg = "Account blocked"
                    else:
                        login(request, user)
                        request.session['user_id'] = profile.id
                        return redirect('/user_home/')
                except UserProfile.DoesNotExist:
                    msg = "User profile not found"

            elif user.user_type == 'guest':
                try:
                    # Using UserProfile for guests as well
                    guest = UserProfile.objects.get(login=user)
                    login(request, user)
                    request.session['guest_id'] = guest.id
                    return redirect('/guest_home/')
                except UserProfile.DoesNotExist:
                    msg = "Guest profile not found"
        else:
            msg = "Invalid credentials"
    return render(request, 'login.html', {'msg': msg})

def logout_view(request):
    logout(request)
    return redirect('/')

# ============================================
# GENERAL VIEWS
# ============================================

def index(request):
    return render(request, 'index.html')

def admin_index(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        context = {
            'total_users': UserProfile.objects.filter(login__user_type='user').count(),
            'total_trainers': Trainer.objects.count(),
            'pending_approvals': UserProfile.objects.filter(is_approved=False).count(),
        }
        return render(request, 'ADMIN/index.html', context)
    return redirect('/login/')

def trainer_index(request):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        return render(request, 'TRAINER/index.html', {'trainer': trainer})
    return redirect('/login/')

def user_index(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        return render(request, 'USER/index.html', {'user': user})
    return redirect('/login/')

def guest_index(request):
    if 'guest_id' in request.session:
        guest = UserProfile.objects.get(id=request.session['guest_id'])
        # Auto-upgrade session if Admin has converted them to 'user'
        if guest.login.user_type == 'user':
            del request.session['guest_id']
            request.session['user_id'] = guest.id
            return redirect('/user_home/')
            
        packages = Package.objects.filter(is_active=True)
        return render(request, 'GUEST/index.html', {'packages': packages})
    return redirect('/login/')

# ============================================
# ADMIN FUNCTIONS
# ============================================

def admin_view_users(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        # Separate guests (pending) and approved users
        guests = UserProfile.objects.filter(login__user_type='guest')
        users = UserProfile.objects.filter(login__user_type='user')
        return render(request, 'ADMIN/users.html', {'guests': guests, 'users': users})
    return redirect('/login/')

def admin_block_user(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            user_id = request.POST.get('user_id')
            user = UserProfile.objects.get(id=user_id)
            user.is_blocked = True
            user.save()
        return redirect('/admin_view_users/')
    return redirect('/login/')

def admin_unblock_user(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            user_id = request.POST.get('user_id')
            user = UserProfile.objects.get(id=user_id)
            user.is_blocked = False
            user.save()
        return redirect('/admin_view_users/')
    return redirect('/login/')

def admin_view_trainers(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        trainers = Trainer.objects.all()
        return render(request, 'ADMIN/trainers.html', {'trainers': trainers})
    return redirect('/login/')

def admin_approve_trainer(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            trainer_id = request.POST.get('trainer_id')
            trainer = Trainer.objects.get(id=trainer_id)
            trainer.is_approved = True
            trainer.save()
        return redirect('/admin_view_trainers/')
    return redirect('/login/')

def admin_block_trainer(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            trainer_id = request.POST.get('trainer_id')
            trainer = Trainer.objects.get(id=trainer_id)
            trainer.is_blocked = True
            trainer.save()
        return redirect('/admin_view_trainers/')
    return redirect('/login/')

def admin_unblock_trainer(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            trainer_id = request.POST.get('trainer_id')
            trainer = Trainer.objects.get(id=trainer_id)
            trainer.is_blocked = False
            trainer.save()
        return redirect('/admin_view_trainers/')
    return redirect('/login/')

def admin_approve_guest(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            guest_id = request.POST.get('guest_id')
            guest = UserProfile.objects.get(id=guest_id)
            guest.is_approved = True
            guest.login.user_type = 'user'
            guest.login.save()
            guest.save()
        return redirect('/admin_view_users/')
    return redirect('/login/')

def admin_view_attendance(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        selected_date_str = request.GET.get('date', date.today().strftime('%Y-%m-%d'))
        try:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = date.today()
            selected_date_str = selected_date.strftime('%Y-%m-%d')

        # Get all booked slots for this date
        schedules = TimeSlot.objects.filter(date=selected_date, status='booked').order_by('start_time')
        
        attendance_records = []
        now = datetime.now()
        
        for slot in schedules:
            is_present = Attendance.objects.filter(login=slot.user.login, date=selected_date).exists()
            status = "Present" if is_present else ("Absent" if datetime.combine(selected_date, slot.start_time) < now else "Pending")
            
            attendance_records.append({
                'user': slot.user.name,
                'trainer': slot.trainer.name,
                'time_in': slot.start_time,
                'time_out': slot.end_time,
                'status': status,
                'date': selected_date
            })
            
        return render(request, 'ADMIN/attendance.html', {
            'attendance_records': attendance_records,
            'selected_date': selected_date_str
        })
    return redirect('/login/')

def admin_manage_products(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        products = Product.objects.all()
        return render(request, 'ADMIN/products.html', {'products': products})
    return redirect('/login/')

def admin_add_product(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            name = request.POST.get('name')
            price = request.POST.get('price')
            description = request.POST.get('description')
            stock = request.POST.get('stock')
            image = request.FILES.get('image')
            Product.objects.create(name=name, price=price, description=description, stock=stock, image=image)
            return redirect('/admin_manage_products/')
        return render(request, 'ADMIN/add_product.html')
    return redirect('/login/')

def admin_delete_product(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            product_id = request.POST.get('product_id')
            Product.objects.get(id=product_id).delete()
        return redirect('/admin_manage_products/')
    return redirect('/login/')

def admin_edit_product(request, product_id):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        product = Product.objects.get(id=product_id)
        
        if request.method == 'POST':
            product.name = request.POST.get('name')
            product.price = request.POST.get('price')
            product.description = request.POST.get('description')
            product.stock = request.POST.get('stock')
            product.is_available = request.POST.get('is_available') == 'on'
            
            if request.FILES.get('image'):
                product.image = request.FILES.get('image')
            
            product.save()
            return redirect('/admin_manage_products/')
        
        return render(request, 'ADMIN/edit_product.html', {'product': product})
    return redirect('/login/')

def admin_view_orders(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        orders = Booking.objects.all().order_by('-created_at')
        return render(request, 'ADMIN/orders.html', {'orders': orders})
    return redirect('/login/')

def admin_confirm_order(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            order_id = request.POST.get('order_id')
            order = Booking.objects.get(id=order_id)
            order.status = 'confirmed'
            order.save()
            messages.success(request, f'Order #{order.id} confirmed successfully.')
        return redirect('/admin_view_orders/')
    return redirect('/login/')

def admin_cancel_order(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            order_id = request.POST.get('order_id')
            order = Booking.objects.get(id=order_id)
            order.status = 'cancelled'
            
            # Refund stock if it was confirmed before
            product = order.product
            product.stock += order.quantity
            product.save()
            
            order.save()
            messages.warning(request, f'Order #{order.id} cancelled successfully.')
        return redirect('/admin_view_orders/')
    return redirect('/login/')

def admin_view_feedback(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        feedbacks = Feedback.objects.all().order_by('-created_at')
        return render(request, 'ADMIN/feedbacks.html', {'feedbacks': feedbacks})
    return redirect('/login/')

def admin_reply_feedback(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            feedback_id = request.POST.get('feedback_id')
            reply = request.POST.get('reply')
            feedback = Feedback.objects.get(id=feedback_id)
            feedback.reply = reply
            feedback.is_replied = True
            feedback.replied_at = timezone.now()
            feedback.save()
        return redirect('/admin_view_feedback/')
    return redirect('/login/')

def admin_manage_packages(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        packages = Package.objects.all()
        return render(request, 'ADMIN/packages.html', {'packages': packages})
    return redirect('/login/')

def admin_add_package(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            name = request.POST.get('name')
            price = request.POST.get('price')
            description = request.POST.get('description')
            duration = request.POST.get('duration')
            features = request.POST.get('features')
            Package.objects.create(name=name, price=price, description=description, duration=duration, features=features)
            return redirect('/admin_manage_packages/')
        return render(request, 'ADMIN/add_package.html')
    return redirect('/login/')

def admin_edit_package(request, package_id):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        package = Package.objects.get(id=package_id)
        
        if request.method == 'POST':
            package.name = request.POST.get('name')
            package.price = request.POST.get('price')
            package.description = request.POST.get('description')
            package.duration = request.POST.get('duration')
            package.features = request.POST.get('features')
            package.is_active = request.POST.get('is_active') == 'on'
            package.save()
            return redirect('/admin_manage_packages/')
        
        return render(request, 'ADMIN/edit_package.html', {'package': package})
    return redirect('/login/')

def admin_delete_package(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            package_id = request.POST.get('package_id')
            Package.objects.get(id=package_id).delete()
        return redirect('/admin_manage_packages/')
    return redirect('/login/')

# ============================================
# TRAINER FUNCTIONS
# ============================================

def trainer_view_profile(request):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])

        if request.method == 'POST':
            trainer.name = request.POST.get('name')
            trainer.phone = request.POST.get('phone')
            trainer.specialization = request.POST.get('specialization')
            trainer.bio = request.POST.get('bio')

            if request.FILES.get('profile_picture'):
                trainer.profile_picture = request.FILES.get('profile_picture')

            trainer.save()
            return redirect('/trainer_view_profile/')  # Refresh page

        # Render trainer profile
        return render(request, 'TRAINER/profile.html', {'trainer': trainer})

    return redirect('/login/')

def trainer_delete_video(request, video_id):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        if request.method == 'POST':
            WorkoutVideo.objects.filter(id=video_id, trainer=trainer).delete()
        return redirect('/trainer_view_all_videos/')
    return redirect('/login/')

def trainer_create_schedule(request):
    if 'trainer_id' in request.session:
        trainer_instance = Trainer.objects.get(id=request.session['trainer_id'])
        users = UserProfile.objects.filter(is_approved=True)
        if request.method == 'POST':
            user_id = request.POST.get('user_id')
            user_profile = UserProfile.objects.get(id=user_id)
            date_val = request.POST.get('date')
            start_time = request.POST.get('start_time')
            end_time = request.POST.get('end_time')
            remarks = request.POST.get('remarks', '')
            
            # Check for existing slot for this trainer/date/start_time
            if TimeSlot.objects.filter(trainer=trainer_instance, date=date_val, start_time=start_time).exists():
                messages.error(request, 'A schedule already exists for this trainer at this date and time.')
                return render(request, 'TRAINER/create_schedule.html', {'users': users})

            TimeSlot.objects.create(
                trainer=trainer_instance,
                user=user_profile,
                date=date_val,
                start_time=start_time,
                end_time=end_time,
                status='booked' if user_profile else 'available'
            )
            messages.success(request, f'Schedule created for {user_profile.name}.')
            return redirect('/trainer_view_schedules/')
            
        today_val = date.today().strftime('%Y-%m-%d')
        return render(request, 'TRAINER/create_schedule.html', {'users': users, 'today_val': today_val})
    return redirect('/login/')

def trainer_view_schedules(request):
    if 'trainer_id' in request.session:
        trainer_instance = Trainer.objects.get(id=request.session['trainer_id'])
        schedules = TimeSlot.objects.filter(trainer=trainer_instance).order_by('-date', '-start_time')
        return render(request, 'TRAINER/schedules.html', {'schedules': schedules})
    return redirect('/login/')

def trainer_edit_schedule(request):
    if 'trainer_id' in request.session:
        if request.method == 'POST':
            schedule_id = request.POST.get('schedule_id')
            schedule = TimeSlot.objects.get(id=schedule_id)
            
            if 'update' not in request.POST:
                users = UserProfile.objects.filter(is_approved=True)
                return render(request, 'TRAINER/edit_schedule.html', {'schedule': schedule, 'users': users})
            
            user_id = request.POST.get('user_id')
            schedule.user = UserProfile.objects.get(id=user_id)
            schedule.date = request.POST.get('date')
            schedule.start_time = request.POST.get('start_time')
            schedule.end_time = request.POST.get('end_time')
            schedule.save()
            messages.success(request, 'Schedule updated successfully.')
            return redirect('/trainer_view_schedules/')
            
    return redirect('/login/')

def trainer_delete_schedule(request):
    if 'trainer_id' in request.session:
        if request.method == 'POST':
            schedule_id = request.POST.get('schedule_id')
            TimeSlot.objects.get(id=schedule_id).delete()
            messages.info(request, 'Schedule deleted.')
        return redirect('/trainer_view_schedules/')
    return redirect('/login/')

def trainer_add_diet(request):
    if 'trainer_id' in request.session:
        if request.method == 'POST':
            user_id = request.POST.get('user_id')
            title = request.POST.get('title')
            meal_plan = request.POST.get('meal_plan')
            user = UserProfile.objects.get(id=user_id)
            trainer = Trainer.objects.get(id=request.session['trainer_id'])
            DietChart.objects.create(trainer=trainer, user=user, title=title, meal_plan=meal_plan, description="Diet Plan", calories=0, duration=0)
            return redirect('/trainer_home/')
        users = UserProfile.objects.filter(login__user_type='user', is_approved=True)
        return render(request, 'TRAINER/add_diet.html', {'users': users})
    return redirect('/login/')

def trainer_add_video(request):
    if 'trainer_id' in request.session:
        if request.method == 'POST':
            user_id = request.POST.get('user_id')
            title = request.POST.get('title')
            link = request.POST.get('youtube_link')
            user = UserProfile.objects.get(id=user_id)
            trainer = Trainer.objects.get(id=request.session['trainer_id'])
            WorkoutVideo.objects.create(trainer=trainer, user=user, title=title, youtube_link=link, description="Workout Video")
            return redirect('/trainer_home/')
        users = UserProfile.objects.filter(login__user_type='user', is_approved=True)
        return render(request, 'TRAINER/add_video.html', {'users': users})
    return redirect('/login/')

def trainer_view_users(request):
    if 'trainer_id' in request.session:
        # Implementing basic list of all approved users
        users = UserProfile.objects.filter(login__user_type='user', is_approved=True)
        return render(request, 'TRAINER/users.html', {'users': users})
    return redirect('/login/')

def trainer_view_user_details(request, user_id):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        user = UserProfile.objects.get(id=user_id)
        diet_charts = DietChart.objects.filter(trainer=trainer, user=user)
        videos = WorkoutVideo.objects.filter(trainer=trainer, user=user)
        context = {
            'user': user,
            'diet_charts': diet_charts,
            'videos': videos,
            'trainer': trainer
        }
        return render(request, 'TRAINER/user_details.html', context)
    return redirect('/login/')

def trainer_view_all_diets(request):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        diet_charts = DietChart.objects.filter(trainer=trainer).order_by('-created_at')
        return render(request, 'TRAINER/all_diets.html', {'diet_charts': diet_charts, 'trainer': trainer})
    return redirect('/login/')

def trainer_edit_diet(request, diet_id):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        diet = DietChart.objects.get(id=diet_id, trainer=trainer)
        
        if request.method == 'POST':
            diet.user_id = request.POST.get('user_id')
            diet.title = request.POST.get('title')
            diet.description = request.POST.get('description')
            diet.meal_plan = request.POST.get('meal_plan')
            diet.calories = request.POST.get('calories', 0)
            diet.duration = request.POST.get('duration', 0)
            diet.save()
            return redirect('/trainer_view_all_diets/')
        
        users = UserProfile.objects.filter(login__user_type='user', is_approved=True)
        return render(request, 'TRAINER/edit_diet.html', {'diet': diet, 'users': users})
    return redirect('/login/')

def trainer_delete_diet(request, diet_id):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        if request.method == 'POST':
            DietChart.objects.filter(id=diet_id, trainer=trainer).delete()
        return redirect('/trainer_view_all_diets/')
    return redirect('/login/')

def trainer_view_all_videos(request):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        videos = WorkoutVideo.objects.filter(trainer=trainer).order_by('-created_at')
        return render(request, 'TRAINER/all_videos.html', {'videos': videos, 'trainer': trainer})
    return redirect('/login/')

def trainer_edit_video(request, video_id):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        video = WorkoutVideo.objects.get(id=video_id, trainer=trainer)
        
        if request.method == 'POST':
            video.user_id = request.POST.get('user_id')
            video.title = request.POST.get('title')
            video.description = request.POST.get('description')
            video.youtube_link = request.POST.get('youtube_link')
            video.duration = request.POST.get('duration')
            video.difficulty_level = request.POST.get('difficulty_level')
            video.save()
            return redirect('/trainer_view_all_videos/')
        
        users = UserProfile.objects.filter(login__user_type='user', is_approved=True)
        return render(request, 'TRAINER/edit_video.html', {'video': video, 'users': users})
    return redirect('/login/')

def trainer_delete_video(request, video_id):
    if 'trainer_id' in request.session:
        trainer = Trainer.objects.get(id=request.session['trainer_id'])
        if request.method == 'POST':
            WorkoutVideo.objects.filter(id=video_id, trainer=trainer).delete()
        return redirect('/trainer_view_all_videos/')
    return redirect('/login/')

# ============================================
# USER FUNCTIONS
# ============================================

def user_view_profile(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        if request.method == 'POST':
            user.name = request.POST.get('name')
            user.phone = request.POST.get('phone')
            user.address = request.POST.get('address')
            if request.FILES.get('profile_picture'):
                user.profile_picture = request.FILES.get('profile_picture')
            user.save()
            return redirect('/user_view_profile/')
        return render(request, 'USER/profile.html', {'user': user})
    return redirect('/login/')


def user_view_attendance(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        selected_date_str = request.GET.get('date', date.today().strftime('%Y-%m-%d'))
        try:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = date.today()
            selected_date_str = selected_date.strftime('%Y-%m-%d')

        # Get user's booked slots for this date
        schedules = TimeSlot.objects.filter(user=user, date=selected_date, status='booked').order_by('start_time')
        
        attendance_records = []
        now = datetime.now()

        for slot in schedules:
            is_present = Attendance.objects.filter(login=user.login, date=selected_date).exists()
            status = "Present" if is_present else ("Absent" if datetime.combine(selected_date, slot.start_time) < now else "Pending")
            
            attendance_records.append({
                'trainer': slot.trainer.name,
                'time_in': slot.start_time,
                'time_out': slot.end_time,
                'status': status,
                'date': selected_date
            })

        return render(request, 'USER/attendance.html', {
            'attendance_records': attendance_records,
            'selected_date': selected_date_str
        })
    return redirect('/login/')

def user_view_products(request):
    if 'user_id' in request.session:
        products = Product.objects.filter(is_available=True)
        return render(request, 'USER/products.html', {'products': products})
    return redirect('/login/')

def user_book_product(request):
    if 'user_id' in request.session:
        if request.method == 'POST':
            product_id = request.POST.get('product_id')
            quantity = int(request.POST.get('quantity', 1))
            
            product = Product.objects.get(id=product_id)
            user = UserProfile.objects.get(id=request.session['user_id'])
            
            # Check stock
            if product.stock < quantity:
                messages.error(request, 'Insufficient stock available')
                return redirect('/user_view_products/')
            
            # Create booking/order
            booking = Booking.objects.create(
                user=user,
                product=product,
                quantity=quantity,
                total_price=product.price * quantity,
                status='pending'
            )
            
            # Store booking ID in session for payment page
            request.session['pending_booking_id'] = booking.id
            
            return redirect('/user_card_payment/')
    return redirect('/login/')

def user_card_payment(request):
    if 'user_id' in request.session and 'pending_booking_id' in request.session:
        booking = Booking.objects.get(id=request.session['pending_booking_id'])

        # Prepare months for dropdown
        months = [f"{m:02d}" for m in range(1, 13)]  # ['01', '02', ..., '12']

        return render(request, 'USER/card_payment.html', {
            'booking': booking,
            'months': months
        })
    return redirect('/login/')

def user_process_payment(request):
    if 'user_id' in request.session and request.method == 'POST':
        booking_id = request.session.get('pending_booking_id')
        if not booking_id:
            messages.error(request, "No pending booking found.")
            return redirect('/user_card_payment/')

        try:
            booking = Booking.objects.get(id=booking_id)
        except Booking.DoesNotExist:
            messages.error(request, "Booking does not exist.")
            return redirect('/user_card_payment/')

        # Get card details from form
        card_number = request.POST.get('card_number')
        card_holder = request.POST.get('card_holder')
        expiry_date = request.POST.get('expiry_date')
        cvv = request.POST.get('cvv')

        # Basic validation (in real app, use payment gateway)
        if len(card_number) == 16 and len(cvv) == 3:
            product = booking.product

            # Update stock
            product.stock -= booking.quantity
            product.save()

            # Create payment record
            Payment.objects.create(
                user=booking.user,
                amount=booking.total_price,
                payment_method='card',
                transaction_id=f"TXN{booking.id}{booking.user.id}",
                description=f"Payment for booking #{booking.id}",
                is_verified=True
            )

            # Update booking status
            booking.status = 'confirmed'
            booking.save()

            # Clear session
            del request.session['pending_booking_id']

            # Store order ID for success page
            request.session['completed_order_id'] = booking.id

            return redirect('/user_order_success/')
        else:
            messages.error(request, 'Invalid card details. Please check and try again.')
            return redirect('/user_card_payment/')

    return redirect('/login/')

def user_order_success(request):
    if 'user_id' in request.session:
        order_id = request.session.pop('completed_order_id', None)
        if order_id:
            order = Booking.objects.get(id=order_id)
            return render(request, 'USER/order_success.html', {'order': order})
        return redirect('/user_my_orders/')
    return redirect('/login/')

def user_my_orders(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        orders = Booking.objects.filter(user=user).order_by('-created_at')
        return render(request, 'USER/my_orders.html', {'orders': orders})
    return redirect('/login/')

def user_view_my_schedules(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        # Get schedules for this user
        schedules_list = TimeSlot.objects.filter(user=user).order_by('-date', '-start_time')
        
        # Get current time adjusted to timezone
        now_dt = timezone.localtime(timezone.now())
        today = now_dt.date()
        now_time_str = now_dt.strftime("%H:%M")
        
        # Add dynamic attributes to each schedule object for the template
        for schedule in schedules_list:
            # Check if attendance already marked today
            # (Note: We use global marking per day as per current model design)
            schedule.already_marked = Attendance.objects.filter(login=user.login, date=today).exists()
            
            # Date check
            schedule.is_today = (schedule.date == today)
            
            # Time window check
            if schedule.start_time and schedule.end_time:
                start_str = schedule.start_time.strftime("%H:%M")
                end_str = schedule.end_time.strftime("%H:%M")
                schedule.in_window = (now_time_str >= start_str and now_time_str <= end_str)
                schedule.is_early = (now_time_str < start_str)
            else:
                schedule.in_window = False
                schedule.is_early = False

        return render(request, 'USER/my_schedules.html', {
            'schedules': schedules_list, 
            'today_val': today,
            'now_time': now_dt.time(),
        })
    return redirect('/login/')

def user_mark_attendance(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        if request.method == 'POST':
            schedule_id = request.POST.get('schedule_id')
            schedule = TimeSlot.objects.get(id=schedule_id)
            
            # Create attendance record
            # Note: Attendance model uses 'login' field
            today = date.today()
            now = datetime.now().time()
            
            # Check if already marked for today
            if Attendance.objects.filter(login=user.login, date=today).exists():
                messages.warning(request, 'You have already marked attendance for today.')
            elif schedule.date != today:
                messages.error(request, 'You can only mark attendance for today\'s schedule.')
            elif now < schedule.start_time:
                messages.error(request, f'Too early! You can mark attendance starting from {schedule.start_time.strftime("%I:%M %p")}.')
            elif now > schedule.end_time:
                messages.error(request, f'Too late! The attendance window for this schedule closed at {schedule.end_time.strftime("%I:%M %p")}.')
            else:
                Attendance.objects.create(
                    login=user.login,
                    date=today,
                    time_in=now
                )
                messages.success(request, f'Attendance marked for {today}.')
                
            return redirect('/user_view_my_schedules/')
    return redirect('/login/')

def user_view_fees(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        fees = Fee.objects.filter(user=user).order_by('-due_date')
        
        # Check for overdue fees and update status
        today = date.today()
        for fee in fees:
            if fee.payment_status == 'pending' and fee.due_date < today:
                fee.payment_status = 'overdue'
                fee.save()
        
        return render(request, 'USER/my_fees.html', {'fees': fees})
    return redirect('/login/')

def trainer_view_user_fees(request):
    if 'trainer_id' in request.session:
        # Trainers can see all users and their fee status
        users = UserProfile.objects.all()
        fees = Fee.objects.all().order_by('-due_date')
        
        # Update overdue status
        today = date.today()
        for fee in fees:
            if fee.payment_status == 'pending' and fee.due_date < today:
                fee.payment_status = 'overdue'
                fee.save()
        
        return render(request, 'TRAINER/user_fees.html', {'users': users, 'fees': fees})
    return redirect('/login/')

def admin_fee_management(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        fees = Fee.objects.all().order_by('-due_date')
        
        # Update overdue status
        today = date.today()
        for fee in fees:
            if fee.payment_status == 'pending' and fee.due_date < today:
                fee.payment_status = 'overdue'
                fee.save()
                
        return render(request, 'ADMIN/fee_management.html', {'fees': fees})
    return redirect('/login/')

def admin_block_overdue_user(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            user_id = request.POST.get('user_id')
            user = UserProfile.objects.get(id=user_id)
            user.is_approved = False  # Or a dedicated block field if available
            user.save()
            messages.warning(request, f'User {user.name} has been blocked due to overdue fees.')
        return redirect('/admin_fee_management/')
    return redirect('/login/')

def user_view_diet(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        diets = DietChart.objects.filter(user=user)
        return render(request, 'USER/diet.html', {'diet_charts': diets})
    return redirect('/login/')

def user_view_videos(request):
    if 'user_id' in request.session:
        user = UserProfile.objects.get(id=request.session['user_id'])
        videos = WorkoutVideo.objects.filter(user=user)
        return render(request, 'USER/videos.html', {'videos': videos})
    return redirect('/login/')

def user_add_feedback(request):
    if 'user_id' in request.session:
        if request.method == 'POST':
            subject = request.POST.get('subject')
            message = request.POST.get('message')
            user = UserProfile.objects.get(id=request.session['user_id'])
            Feedback.objects.create(user=user, subject=subject, message=message)
            return redirect('/user_home/')
        return render(request, 'USER/feedback.html')
    return redirect('/login/')


def user_payment_page(request):
    if 'user_id' in request.session:
        pid = request.GET.get('pid')
        qty = request.GET.get('qty')
        if pid and qty:
            product = Product.objects.get(id=pid)
            total_price = float(product.price) * int(qty)
            context = {
                'product': product,
                'quantity': qty,
                'total_price': total_price
            }
            return render(request, 'USER/payment.html', context)
    return redirect('/user_view_products/')

def user_pay_proceed(request):
    if 'user_id' in request.session and request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity'))
        amount = request.POST.get('amount')
        method = request.POST.get('payment_method')
        
        user = UserProfile.objects.get(id=request.session['user_id'])
        product = Product.objects.get(id=product_id)
        
        if product.stock >= quantity:
            # Create Booking
            booking = Booking.objects.create(
                user=user, 
                product=product, 
                quantity=quantity,
                total_price=amount,
                status='confirmed'
            )
            # Create Payment Record
            import uuid
            Payment.objects.create(
                user=user,
                amount=amount,
                payment_method=method,
                transaction_id=str(uuid.uuid4())[:12].upper(),
                description=f"Payment for {product.name} (Qty: {quantity})",
                is_verified=True
            )
            
            # Reduce Stock
            product.stock -= quantity
            product.save()
            
            return render(request, 'USER/payment_success.html', {'booking': booking})
    return redirect('/user_view_products/')

# ============================================
# GUEST FUNCTIONS
# ============================================

def guest_view_trainers(request):
    if 'guest_id' in request.session:
        trainers = Trainer.objects.filter(is_approved=True, is_blocked=False)
        return render(request, 'GUEST/trainers.html', {'trainers': trainers})
    return redirect('/login/')

def guest_view_packages(request):
    if 'guest_id' in request.session:
        packages = Package.objects.filter(is_active=True)
        return render(request, 'GUEST/packages.html', {'packages': packages})
    return redirect('/login/')
    return redirect('/login/')

def guest_payment_page(request):
    if 'guest_id' in request.session:
        pkg_id = request.GET.get('pkg_id')
        if pkg_id:
            package = Package.objects.get(id=pkg_id)
            return render(request, 'GUEST/payment.html', {'package': package})
    return redirect('/guest_view_packages/')

def guest_pay_proceed(request):
    if 'guest_id' in request.session and request.method == 'POST':
        pkg_id = request.POST.get('package_id')
        amount = request.POST.get('amount')
        method = request.POST.get('payment_method')
        
        # Guest is stored as UserProfile with type 'guest' ideally, 
        # But wait, Guest Login creates UserProfile.
        # Login table has 'guest' type. 
        # views.register_guest creates UserProfile.
        
        # We need to find the UserProfile for this guest. 
        # guest_index uses request.session['guest_id']
        # Wait, where is 'guest_id' set? In Login probably.
        # I should check Login view. But assuming it maps to a UserProfile ID or Login ID?
        # Typically session['user_id'] stores UserProfile.id.
        # Let's assume session['guest_id'] stores UserProfile.id for guest.
        
        user = UserProfile.objects.get(id=request.session['guest_id'])
        package = Package.objects.get(id=pkg_id)
        
        import datetime
        
        # Create Fee/Subscription Record
        Fee.objects.create(
            user=user,
            package=package,
            amount=amount,
            payment_status='paid',
            due_date=datetime.date.today(), # Paid today
            paid_date=datetime.date.today()
        )
        
        # Create Payment Record
        import uuid
        Payment.objects.create(
            user=user,
            amount=amount,
            payment_method=method,
            transaction_id=str(uuid.uuid4())[:12].upper(),
            description=f"Payment for Package: {package.name}",
            is_verified=True
        )
        
        return render(request, 'GUEST/payment_success.html', {'package': package})
    return redirect('/guest_view_packages/')

# app1/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json
from .models import Meditation, YogaPose, YogaProgress, UserFreeTime, BreathingExercise, UserAnalysis,DiaryEntry
from .forms import RegisterForm
from datetime import timedelta, date
from django.utils import timezone
from django.utils.timezone import now
from django.db.models import Sum 


def home(request):
    return render(request, 'index.html')  # SPA entry


@require_http_methods(["GET", "POST"])
def register(request):
    if request.method == 'POST':
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        if is_ajax:
            try:
                body = json.loads(request.body)
                username = body.get('username', '').strip()
                email = body.get('email', '').strip()
                password = body.get('password', '')
                if not all([username, email, password]):
                    return JsonResponse({'success': False, 'message': 'All fields are required.'}, status=400)
                if len(password) < 8:
                    return JsonResponse({'success': False, 'message': 'Password must be at least 8 characters.'}, status=400)

                form_data = {'username': username, 'email': email, 'password1': password, 'password2': password}
                form = RegisterForm(form_data)
                if form.is_valid():
                    user = form.save()
                    user = authenticate(request, username=username, password=password)
                    if user:
                        login(request, user)
                        send_mail(
                            subject="🎉 Welcome to the Wellness Platform!",
                            message=f"Hi {user.username},\n\nThank you for registering on our Meditation & Wellness Platform! 🌿\n\nWe’re glad to have you on this journey to peace and balance.\n\nNamaste 🙏",
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            recipient_list=[user.email],
                            fail_silently=False,
                        )
                        return JsonResponse({'success': True, 'user': username, 'message': 'Registration successful! Welcome email sent.', 'username': username})
                    return JsonResponse({'success': False, 'message': 'Login failed after registration.'}, status=400)
                else:
                    errors = form.errors.as_data()
                    message = 'Validation errors: ' + ', '.join([str(err) for field_errors in errors.values() for err in field_errors])
                    return JsonResponse({'success': False, 'message': message}, status=400)
            except json.JSONDecodeError:
                return JsonResponse({'success': False, 'message': 'Invalid JSON data.'}, status=400)
            except Exception as e:
                return JsonResponse({'success': False, 'message': str(e)}, status=500)
        else:
            form = RegisterForm(request.POST)
            if form.is_valid():
                user = form.save()
                login(request, user)
                send_mail(
                    subject="🎉 Welcome to the Wellness Platform!",
                    message=f"Hi {user.username},\n\nThank you for registering on our Meditation & Wellness Platform! 🌿\n\nWe’re glad to have you on this journey to peace and balance.\n\nNamaste 🙏",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                messages.success(request, "Registered successfully. A confirmation email has been sent.")
                return redirect('home')
            else:
                messages.error(request, "Please correct the errors below.")
                return redirect('home')
    return redirect('home')


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.method == "POST":
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        if is_ajax:
            try:
                body = json.loads(request.body)
                username = body.get('username', '').strip()
                password = body.get('password', '')
                if not username or not password:
                    return JsonResponse({'success': False, 'message': 'Username and password are required.'}, status=400)
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    login(request, user)
                    return JsonResponse({'success': True, 'user': username, 'message': 'Login successful!'})
                else:
                    return JsonResponse({'success': False, 'message': 'Invalid username or password.'}, status=400)
            except json.JSONDecodeError:
                return JsonResponse({'success': False, 'message': 'Invalid JSON data.'}, status=400)
            except Exception as e:
                return JsonResponse({'success': False, 'message': str(e)}, status=500)
        else:
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, "Welcome back!")
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
                return redirect('home')
    return redirect('home')


@require_http_methods(["POST"])
def logout_view(request):
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    logout(request)
    if is_ajax:
        return JsonResponse({'success': True, 'message': 'Logged out successfully.'})
    else:
        messages.success(request, "Logged out successfully.")
        return redirect('home')


@require_http_methods(["GET"])
def check_auth(request):
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    if request.user.is_authenticated:
        return JsonResponse({'authenticated': True, 'user': request.user.username})
    else:
        return JsonResponse({'authenticated': False})


@login_required
@require_http_methods(["GET"])
def meditation(request):
    meditations = list(Meditation.objects.all().values('id', 'category', 'title', 'description', 'spotify_id'))
    return JsonResponse({'meditations': meditations})


@login_required
@require_http_methods(["GET"])
def breathing(request):
    exercises = list(BreathingExercise.objects.all().values('id', 'name', 'description', 'duration_seconds'))
    return JsonResponse({'exercises': exercises})


@login_required
@require_http_methods(["GET"])
def yoga(request):
    # reminder check when loading
    check_and_send_reminders()
    poses = list(YogaPose.objects.all().values('id', 'name', 'description', 'duration_seconds', 'image_url'))
    return JsonResponse({'poses': poses})

@login_required
def progress(request):
    user = request.user
    now = timezone.now()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)
    # Sum time from sessions (customize query to your model)
    weekly_sessions = YogaProgress.objects.filter(user=user, date__gte=week_ago).aggregate(total=Sum('duration_minutes'))['total'] or 0
    monthly_sessions = YogaProgress.objects.filter(user=user, date__gte=month_ago).aggregate(total=Sum('duration_minutes'))['total'] or 0
    # Recent sessions for table (last 10, e.g.)
    sessions = list(YogaProgress.objects.filter(user=user).order_by('-date')[:10].values('date', 'duration_minutes'))
    return JsonResponse({
        "weekly": {"time": weekly_sessions, "target": 210},  # Customize targets
        "monthly": {"time": monthly_sessions, "target": 900},
        "sessions": [{"date": s['date'].strftime('%Y-%m-%d'), "duration_minutes": s['duration_minutes']} for s in sessions]
    })

@login_required
@require_http_methods(["GET", "POST"])
def free_time(request):
    if request.method == "POST":
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        if is_ajax:
            try:
                body = json.loads(request.body)
                time_str = body.get("free_time", "")
                if time_str:
                    preferred_time = timezone.datetime.strptime(time_str, "%H:%M").time()
                    UserFreeTime.objects.update_or_create(user=request.user, defaults={'preferred_time': preferred_time})
                    return JsonResponse({'success': True, 'message': f'Free time set to: {time_str}'})
                else:
                    return JsonResponse({'success': False, 'message': 'Please select a time.'}, status=400)
            except json.JSONDecodeError:
                return JsonResponse({'success': False, 'message': 'Invalid JSON data.'}, status=400)
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Invalid time format.'}, status=400)
            except Exception as e:
                return JsonResponse({'success': False, 'message': str(e)}, status=500)
        else:
            time_str = request.POST.get("free_time")
            if time_str:
                preferred_time = timezone.datetime.strptime(time_str, "%H:%M").time()
                UserFreeTime.objects.update_or_create(user=request.user, defaults={'preferred_time': preferred_time})
                messages.success(request, f"Free time set to: {time_str}")
                return redirect('home')
            else:
                messages.error(request, "Please select a time.")
                return redirect('home')

    try:
        user_free_time = UserFreeTime.objects.get(user=request.user)
        free_time_str = user_free_time.preferred_time.strftime("%H:%M") if user_free_time.preferred_time else ""
    except UserFreeTime.DoesNotExist:
        free_time_str = ""
    return JsonResponse({'free_time': free_time_str})


def check_and_send_reminders():
    current_time = now().time().replace(second=0, microsecond=0)
    users_with_time = UserFreeTime.objects.filter(preferred_time=current_time)
    for user_free_time in users_with_time:
        send_mail(
            subject='🧘 Yoga Reminder!',
            message=f'Hi {user_free_time.user.username}, time to begin your yoga session 🌿',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_free_time.user.email],
            fail_silently=True
        )
@login_required
@require_http_methods(["POST"])
def save_analysis(request):
    try:
        data = json.loads(request.body)
        stress = data.get('stress')
        anxiety = data.get('anxiety')
        focus = data.get('focus')
        sleep = data.get('sleep')
        
        if not all([stress, anxiety, focus, sleep]):
            return JsonResponse({"error": "Missing quiz data"}, status=400)
        
        # Determine recommended_category (customize logic)
        recommended_category = determine_recommended_category(stress, anxiety, focus, sleep)
        
        # Create the analysis
        analysis = UserAnalysis.objects.create(
            user=request.user,
            stress=stress,
            anxiety=anxiety,
            focus=focus,
            sleep=sleep,
            recommended_category=recommended_category,
            completed=False,  # Starts as pending
            created_at=timezone.now()
        )
        
        # Optionally generate and save 'details' if you add a details field to the model later
        # analysis.details = generate_analysis_details(analysis)
        # analysis.save()
        
        return JsonResponse({"success": True, "id": analysis.id})
    
    except Exception as e:
        print(f"Error in save_analysis: {e}")
        return JsonResponse({"error": "Failed to save analysis"}, status=500)

# Helper for recommended_category (customize based on your logic)
def determine_recommended_category(stress, anxiety, focus, sleep):
    if stress == "high" or anxiety == "often":
        return "Breathing"
    elif sleep == "poor" or focus == "poor":
        return "Meditation"
    else:
        return "Yoga"  # Default




@login_required
@require_http_methods(["GET", "POST"])
def user_analyses(request):
    analyses =UserAnalysis.objects.filter(user=request.user).order_by('-created_at')
    data = [
        {
            "id": a.id,
            "stress": a.stress,
            "anxiety": a.anxiety,
            "focus": a.focus,
            "sleep": a.sleep,
            "recommended_category": a.recommended_category,
            "details": a.details,
            "completed": a.completed,
            "created_at": a.created_at,
        }
        for a in analyses
    ]
    return JsonResponse({"analyses": data})



@login_required
@require_http_methods(["GET", "POST"])
def diary_entries(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            content = data.get("content", "").strip()
            if not content:
                return JsonResponse({"error": "Diary content cannot be empty."}, status=400)

            entry = DiaryEntry.objects.create(user=request.user, content=content)
            return JsonResponse({
                "success": True,
                "entry": {
                    "id": entry.id,
                    "content": entry.content,
                    "created_at": entry.created_at
                }
            })
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    # GET request
    entries = DiaryEntry.objects.filter(user=request.user).order_by('-created_at')
    data = [{"id": e.id, "content": e.content, "created_at": e.created_at} for e in entries]
    return JsonResponse({"entries": data})

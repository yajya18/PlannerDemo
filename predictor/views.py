import joblib
import os
from django.http import JsonResponse
from django.shortcuts import render, redirect
import numpy as np
import json
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from .forms import RegisterForm
from .models import RegistrationInfo, BreakdownData


# Load ML model once when Django starts
model_path = os.path.join(os.path.dirname(__file__), "financial_planner_v4_model.pkl")
model = joblib.load(model_path)

    
def financial_form(request):
    return render(request, 'predictor/financial_form.html')

def register(request):
    if request.method=='POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            first_name = form.cleaned_data.get('first_name')
            last_name = form.cleaned_data.get('last_name')
            username = form.cleaned_data.get('username')
            email = form.cleaned_data.get('email')
            RegistrationInfo.first_name = first_name
            RegistrationInfo.last_name = last_name
            RegistrationInfo.username = username
            RegistrationInfo.email = email
            RegistrationInfo.save()
            login(request, user)
            return redirect('financial_form')
    else:
        form = RegisterForm()
    return render (request, 'registration/register.html', {'form':form})

@login_required
def predict_plan(request):
    if request.method=='POST':
        try:
            income = float(request.POST.get('income'))
            expenses = float(request.POST.get('expenses'))
            goal_amount = float(request.POST.get('goal_amount', 0))
            goal_duration = float(request.POST.get('goal_duration', 12))
            risk_profile = request.POST.get('risk_profile', 'balanced')

            features = np.array([[income, expenses]])
            preds = model.predict(features)[0]
            labels = ['savings', 'fun&leisure', 'investments', 'essesntial', 'emergency']

            preds = np.maximum(preds,0.01)
            preds_sum = np.sum(preds)
            scaled_preds = preds/preds_sum*income

            breakdown = {labels[i]: round(scaled_preds[i], 0) for i in range(len(labels))}
            breakdown_percentages = {k: round((v / income) * 100, 0) for k, v in breakdown.items()}

            risk_returns = {'conservative': 0.06, 'balanced': 0.09, 'aggressive': 0.12}
            annual_returns = risk_returns.get(risk_profile, 0.09)
            monthly_returns = annual_returns/12
            monthly_investments = breakdown['investments']

            goal_pressure = goal_amount / (goal_duration * (income - expenses + 1e-6))
            feasible = "Feasible" if goal_pressure < 0.4 else "Tight" if goal_pressure < 0.7 else "Unrealistic"

            return JsonResponse({
                "Breakdown ": breakdown ,
                "Breakdown percentage": breakdown_percentages,
                "Goal Analysis": {
                    "Goal Amount ":goal_amount,
                    "Duration (in months)": goal_duration,
                    "Feasibility ": feasible,
                    "Goal Pressure ": round(goal_pressure,2)
                },
                "Profile": risk_profile.capitalize(),
            })
    
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)


    else:
        return JsonResponse({'error': 'Invalid request method'}, status = 405)
    
def edit(request):
    return render(request, 'predictor/edit_details.html')

@login_required
def edit_plan(request):
    if request.method=='POST':
        try:
            income = float(request.POST.get('income'))
            expenses = float(request.POST.get('expenses'))
            goal_amount = float(request.POST.get('goal_amount', 0))
            goal_duration = float(request.POST.get('goal_duration', 12))
            risk_profile = request.POST.get('risk_profile', 'balanced')

            features = np.array([[income, expenses]])
            preds = model.predict(features)[0]
            labels = ['savings', 'fun&leisure', 'investments', 'essesntial', 'emergency']

            preds = np.maximum(preds,0.01)
            preds_sum = np.sum(preds)
            scaled_preds = preds/preds_sum*income

            breakdown = {labels[i]: round(scaled_preds[i], 0) for i in range(len(labels))}
            breakdown_percentages = {k: round((v / income) * 100, 0) for k, v in breakdown.items()}

            risk_returns = {'conservative': 0.06, 'balanced': 0.09, 'aggressive': 0.12}
            annual_returns = risk_returns.get(risk_profile, 0.09)
            monthly_returns = annual_returns/12
            monthly_investments = breakdown['investments']

            goal_pressure = goal_amount / (goal_duration * (income - expenses + 1e-6))
            feasible = "Feasible" if goal_pressure < 0.4 else "Tight" if goal_pressure < 0.7 else "Unrealistic"

            return JsonResponse({
                "Breakdown ": breakdown ,
                "Breakdown percentage": breakdown_percentages,
                "Goal Analysis": {
                    "Goal Amount ":goal_amount,
                    "Duration (in months)": goal_duration,
                    "Feasibility ": feasible,
                    "Goal Pressure ": round(goal_pressure,2)
                },
                "Profile": risk_profile.capitalize(),
            })
    
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)


    else:
        return JsonResponse({'error': 'Invalid request method'}, status = 405)
    
@login_required
def profile_view(request):
    profile = request.user.RegistrationInfo
    data = {
        'username':request.user.username,
        'email': request.user.email,
        'first_name':request.user.first_name,
        'last_name':request.user.last_name,
    }
    return JsonResponse(data)

@csrf_exempt
@login_required
def breakdownData(request):
    if request.method == 'POST':
        income = float(request.POST.get('income'))
        goal_duration = int(request.POST.get('goal_duration'))
        goal_amount = float(request.POST.get('goal_amount'))

        extra = BreakdownData.objects.create(
            user=request.user,
            income=request.user.income,
            goal_amount=request.user.goal_amount,
            goal_duration=request.user.goal_duration,
        )

        return JsonResponse({"message": "Data saved successfully"})
    return JsonResponse({"error": "Invalid request"}, status=400)

@login_required
def give_breakdownData(request):
    user_data = breakdownData.objects.filter(user=request.user)
    data_list = list(user_data.values())
    return JsonResponse({"extra_data": data_list})

def go_to_home(request):
    return redirect('http://localhost:5173/')
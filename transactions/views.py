from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Transaction, Category
from .forms import TransactionForm

@login_required
def dashboard(request):
    transactions = Transaction.objects.filter(user=request.user)
    
    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expense

    breakdown = transactions.filter(type='expense').values('category__name').annotate(total=Sum('amount')).order_by('-total')
    category_breakdown = []
    for item in breakdown:
        pct = (item['total'] / total_expense * 100) if total_expense else 0
        category_breakdown.append({**item, 'pct': pct})

    context = {
        'transactions': transactions[:10],
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'category_breakdown': category_breakdown,
    }
    return render(request, 'dashboard.html', context)

@login_required
def add_transaction(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            return redirect('dashboard')
    else:
        form = TransactionForm()
    return render(request, 'add_transaction.html', {'form': form})
import csv
from django.http import HttpResponse

@login_required
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="transactions.csv"'

    writer = csv.writer(response)
    writer.writerow(['Title', 'Amount', 'Type', 'Category', 'Date', 'Note'])

    transactions = Transaction.objects.filter(user=request.user)
    for tx in transactions:
        writer.writerow([tx.title, tx.amount, tx.type, tx.category, tx.date, tx.note])

    return response
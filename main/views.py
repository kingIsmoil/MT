from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Ticket, Comment
from .forms import TicketForm, CommentForm
from django.contrib.auth import get_user_model
from django.db.models import Q

def welcome(request):
    return render(request,"welcome.html")

User = get_user_model()


@login_required
def home_view(request):
    user = request.user
    query = request.GET.get('q', '')
    context = {}

    if user.role == 'operator':
        tickets = Ticket.objects.filter(created_by=user)

    elif user.role == 'back_office':
        tickets = Ticket.objects.filter(assigned_to=user)

    elif user.is_superuser or user.role == 'admin':
        users_count = User.objects.count()
        context['users_count'] = users_count
        tickets = None
    else:
        tickets = None

    if tickets is not None and query:
        tickets = tickets.filter(
            Q(client_name__icontains=query) |
            Q(client_phone__icontains=query)
        )

    context['tickets'] = tickets
    context['query'] = query
    return render(request, 'home.html', context)




@login_required
def ticket_detail_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    comments = ticket.comments.all().order_by('-created_at')

    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.ticket = ticket
            comment.author = request.user
            comment.save()
            return redirect('ticket_detail', pk=ticket.pk)
    else:
        comment_form = CommentForm()

    return render(request, 'ticket_detail.html', {
        'ticket': ticket,
        'comments': comments,
        'comment_form': comment_form,
    })


@method_decorator(login_required, name='dispatch')
class TicketCreateView(CreateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'ticket_form.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


@method_decorator(login_required, name='dispatch')
class TicketUpdateView(UpdateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'ticket_form.html'  
    success_url = reverse_lazy('home')

    def get_template_names(self):
        user = self.request.user
        if user.role == 'back_office':
            return ['ticket_update_status.html']
        return ['ticket_form.html']

    def get_form_class(self):
        user = self.request.user
        if user.role == 'back_office':
            from django import forms
            class StatusForm(forms.ModelForm):
                class Meta:
                    model = Ticket
                    fields = ['status']
                    widgets = {
                        'status': forms.Select(attrs={'class': 'form-select'}),
                    }
            return StatusForm
        return self.form_class


@method_decorator(login_required, name='dispatch')
class TicketDeleteView(DeleteView):
    model = Ticket
    template_name = 'ticket_confirm_delete.html'
    success_url = reverse_lazy('home')



@method_decorator(login_required, name='dispatch')
class CommentDetailView(DetailView):
    model = Comment
    template_name = 'comment_detail.html'
    context_object_name = 'comment'


@method_decorator(login_required, name='dispatch')
class CommentCreateView(CreateView):
    model = Comment
    form_class = CommentForm
    template_name = 'comment_form.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        form.instance.author = self.request.user
        ticket_id = self.kwargs.get('pk')
        form.instance.ticket_id = ticket_id
        return super().form_valid(form)


@method_decorator(login_required, name='dispatch')
class CommentUpdateView(UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'comment_form.html'
    success_url = reverse_lazy('home')


@method_decorator(login_required, name='dispatch')
class CommentDeleteView(DeleteView):
    model = Comment
    template_name = 'comment_confirm_delete.html'
    success_url = reverse_lazy('home')

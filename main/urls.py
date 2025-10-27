from django.urls import path
from .views import *
urlpatterns = [
    path('',welcome,name='welcome'),
    path("ticket_create",TicketCreateView.as_view(),name="ticket_create"),
    path("ticket_detail/<int:pk>",ticket_detail_view,name="ticket_detail"),
    path('ticket_edit/<int:pk>',TicketUpdateView.as_view(),name='ticket_edit'),
    path("ticlet_delete/<int:pk>",TicketDeleteView.as_view(),name="ticket_delete"),
    path('ticket/<int:pk>/', TicketUpdateView.as_view(), name='ticket'),

    path('comment_create/<int:pk>', CommentCreateView.as_view(), name='comment_create'),
    path('comment_detail/<int:pk>', CommentDetailView.as_view(), name='comment_detail'),
    path('comment_edit/<int:pk>', CommentUpdateView.as_view(), name='comment_edit'),
    path('comment_delete/<int:pk>', CommentDeleteView.as_view(), name='comment_delete'),

    path("home",home_view,name="home")

]
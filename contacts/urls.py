from django.urls import path

from contacts import views

app_name = 'contacts'

urlpatterns = [
    path('upload/', views.contacts_upload, name='upload'),
    path('export/', views.contacts_export, name='export'),
]

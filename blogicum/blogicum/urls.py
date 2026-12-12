from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.forms import UserCreationForm
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')),
    path('auth/registration/',
         CreateView.as_view(
             template_name='registration/registration_form.html',
             form_class=UserCreationForm,
             success_url=reverse_lazy('login')),
         name='registration'),
    path('pages/', include('pages.urls', namespace='pages')),
    # Можно лучше:
    # Объяснить, что чтобы случайно не затереть стандартные урлы - наши
    # нужно перенести в конец

    # Надо исправить:
    # Урлы приложения blog подключаются именно таким образом и никак иначе.
    path('', include('blog.urls', namespace='blog')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
handler404 = 'pages.views.page_not_found'
handler500 = 'pages.views.server_error'

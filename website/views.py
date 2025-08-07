from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from .forms import WebsiteUpdateForm
from .models import Website
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import os
from django.contrib.auth.decorators import login_required
from .forms import WebsiteForm
from .models import Website
import openai
from django.conf import settings
from main.utils import is_allowed 
from django.http import Http404



# @method_decorator(login_required, name='dispatch')
# class WebsiteCreateView(View):
#     def get(self, request):
#         form = WebsiteForm()
#         return render(request, 'website/create.html', {'form': form})

#     def post(self, request):
#         form = WebsiteForm(request.POST)
#         if form.is_valid():
#             title = form.cleaned_data['title']
#             business_type = form.cleaned_data['business_type']
#             industry = form.cleaned_data['industry']

#             openai.api_key = settings.OPENAI_API_KEY
#             try:
#                 response = openai.ChatCompletion.create(
#                     model="gpt-3.5-turbo",
#                     messages=[
#                         {"role": "system", "content": "You are a helpful assistant that creates website content."},
#                         {"role": "user", "content": f"Generate content for a {business_type} business in the {industry} industry. Include a hero section, an about section, and a list of services."}
#                     ],
#                     temperature=0.7,
#                     max_tokens=500
#                 )
#                 ai_text = response.choices[0].message['content'].strip()

#                 structured_data = {
#                     "hero": f"Welcome to our {business_type.title()} in {industry.title()}!",
#                     "about": ai_text.split("\n")[0],
#                     "services": [line.strip("- ").strip() for line in ai_text.split("\n")[1:] if line.startswith("-")],
#                     "image_url": "https://via.placeholder.com/800x300?text=Business+Banner"
#                 }

#                 website = Website(
#                     user_id=str(request.user.id),
#                     title=title,
#                     content=structured_data
#                 )
#                 website.save()
#                 return redirect('website_list')

#             except Exception as e:
#                 return render(request, 'website/create.html', {'form': form, 'error': str(e)})

#         return render(request, 'website/create.html', {'form': form})

import re

def normalize_path(path):
    path = re.sub(r'/\d+/', '/<id>/', path)
    path = re.sub(r'/[0-9a-fA-F-]{36}/', '/<id>/', path) 
    return path



@method_decorator(login_required, name='dispatch')
class WebsiteCreateView(View):
    print("inside create")
    def get(self, request):
        print("==request.path",request.path, request.method)
        if not is_allowed(request.user, normalize_path(request.path), request.method):
            return render(request, 'website/403.html', status=403)

        form = WebsiteForm()
        return render(request, 'website/create.html', {'form': form})

    def post(self, request):
        if not is_allowed(request.user, normalize_path(request.path), request.method):
            return render(request, 'website/403.html', status=403)

        form = WebsiteForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data['title']
            business_type = form.cleaned_data['business_type']
            industry = form.cleaned_data['industry']

            # generate or mock AI content
            ai_text = (
                "We are passionate about delivering quality service.\n"
                "- Service One\n- Service Two\n- Service Three"
            )
            if hasattr(settings, 'OPENAI_API_KEY') and settings.OPENAI_API_KEY:
                try:
                    openai.api_key = settings.OPENAI_API_KEY
                    response = openai.ChatCompletion.create(
                        model="gpt-3.5-turbo",
                        messages=[
                            {"role": "system", "content": "You are a helpful assistant that creates website content."},
                            {"role": "user", "content": f"Generate content for a {business_type} business in the {industry} industry. Include a hero section, an about section, and a list of services."}
                        ],
                        temperature=0.7,
                        max_tokens=500
                    )
                    ai_text = response.choices[0].message['content'].strip()
                except Exception as e:
                    return render(request, 'website/create.html', {'form': form, 'error': str(e)})

            structured_data = {
                "hero": f"Welcome to our {business_type.title()} in {industry.title()}!",
                "about": ai_text.split("\n")[0],
                "services": [line.strip("- ").strip() for line in ai_text.split("\n")[1:] if line.startswith("-")],
                "image_url": "https://via.placeholder.com/800x300?text=Business+Banner"
            }

            Website.objects.create(user_id=str(request.user.id), title=title, content=structured_data)
            return redirect('website_list')

        return render(request, 'website/create.html', {'form': form})


@method_decorator(login_required, name='dispatch')
class WebsiteListView(View):
    def get(self, request):
        if not is_allowed(request.user, request.path, request.method):
            return render(request, 'website/403.html', status=403)

        user = request.user
        if user.role.name == 'admin':
            websites = Website.objects.all()
        elif user.role.name == 'editor':
            websites = Website.objects.filter(user_id=str(user.id))
        else:
            websites = Website.objects.none()  # View-only or no access

        return render(request, 'website/list.html', {'websites': websites})

from mongoengine.errors import DoesNotExist


@method_decorator(csrf_exempt, name='dispatch')
class WebsiteDetailView(LoginRequiredMixin, View):
    template_name = 'website/details.html'

    def get(self, request, pk):
        if not is_allowed(request.user,  request.path, request.method):
            return render(request, 'website/403.html', status=403)

        try:
            website = Website.objects.get(id=pk)
        except Website.DoesNotExist:
            return render(request, 'website/not_found.html', {'error': 'Website not found'}, status=404)

        if request.user.role.name == 'viewer' or (website.user_id != str(request.user.id) and request.user.role.name != 'admin'):
            return render(request, 'website/not_found.html', {'error': 'Permission denied'}, status=403)

        form = WebsiteUpdateForm(initial={
            'title': website.title,
            'hero': website.content.get('hero', ''),
            'about': website.content.get('about', ''),
            'services': ', '.join(website.content.get('services', [])),
            'image_url': website.content.get('image_url', ''),
        })

        return render(request, self.template_name, {'form': form, 'website': website})

    def post(self, request, pk):
        if not is_allowed(request.user,  request.path, request.method):
            return render(request, 'website/403.html', status=403)

        try:
            website = Website.objects.get(id=pk)
        except Website.DoesNotExist:
            return render(request, 'website/not_found.html', {'error': 'Website not found'}, status=404)

        form = WebsiteUpdateForm(request.POST)

        if form.is_valid():
            website.title = form.cleaned_data['title']
            website.content = {
                "hero": form.cleaned_data['hero'],
                "about": form.cleaned_data['about'],
                "services": [s.strip() for s in form.cleaned_data['services'].split(',')],
                "image_url": form.cleaned_data['image_url'],
            }
            website.save()
            return redirect('website_list')

        return render(request, self.template_name, {'form': form, 'website': website})




from bson import ObjectId

class WebsiteDeleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        if not is_allowed(request.user,  request.path, request.method):
            return render(request, '403.html', status=403)

        try:
            website = Website.objects.get(id=pk)  # UUID used directly
        except Website.DoesNotExist:
            return render(request, 'website/not_found.html', {'error': 'Website not found'}, status=404)

        # Only allow Admin or owner (if Editor)
        if request.user.role.name == 'viewer' or (website.user_id != str(request.user.id) and request.user.role.name != 'admin'):
            return render(request, 'website/403.html', {'error': 'Permission denied'}, status=403)

        website.delete()
        return redirect('website_list')


def preview_website(request, id):
    try:
        website = Website.objects.get(id=id)  # UUID as string, not ObjectId
    except Website.DoesNotExist:
        raise Http404("Website not found")

    return render(request, 'website/preview.html', {
        'title': website.title,
        'hero': website.content.get('hero', ''),
        'about': website.content.get('about', ''),
        'services': website.content.get('services', []),
        'image_url': website.content.get('image_url', ''),
    })


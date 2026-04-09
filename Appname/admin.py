from django.contrib import admin
from Appname.models import *
from django import forms

# Register your models here.
admin.site.register(ContactForm)

class Way(admin.ModelAdmin):
     list_display = ('title','image',)
admin.site.register(Why,Way)

class trainer(admin.ModelAdmin):
     list_display = ('Name','image',)
admin.site.register(Trainer,trainer)
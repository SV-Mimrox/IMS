"""InventoryManagementSystem URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from inventoryapp.views import *
from inventoryapp import views
from django.shortcuts import redirect
from django.urls import path
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', login),
    path('logout/', logout,),
    path('dashboard/',dashboard,name='dashboard'),
    path('category/',category,name = 'category'),
    path('inventory/',inventory,name='inventory'),
    path('suppliers/',suppliers,name='suppliers'),
    path('purchaselist/',purchaselist,name='purchaselist'),
    path('saleslist/',saleslist,name='saleslist'),
    path('salesbill/<int:id>',salesbill,name='salebill'),
    path('addcategory/',addcategory,name='addcategory'),
    path('addinventory/',addinventory,name='addinventory'),
    path('addsupplier/',addsuppliers,name='addsupplier'),
    path('newpurchase/',newpurchase,name='newpurchase'),
    path('purchasebill/<int:id>',purchasebill,name='purchasebill'),
    path('deletepurchase/',deletepurchase,name='deletepurchase'),
    path('newsale/',newsale,name='newsale'),
    path('editcategory/<int:id>/',editcategory, name='editcategory'),
    path('deletecategory/',deletecategory, name='deletecategory'),   
    path('editinventory/<int:id>/',editinventory,name='editinventory'),
    path('deleteinventory/',deleteinventory,name='deleteinventory'),
    path('editsupplier/<int:id>/',editsupplier,name = 'editsupplier'),
    path('deletesuppliers/',deletesuppliers,name='deletesuppliers'),
    path('deletesales/',deletesales,name='deletesales'),
    path('profile/',profile,name='profile'),
    path('search-category/',searchcategory,name='searchcategory'),
    path('customer/',customer,name='customer'),
    path('addcustomer/',addcustomer,name='addcustomer'),
    path('editcustomer/<int:id>',editcustomer,name='editcustomer'),
    path('deletecustomer/',deletecustomer,name='deletecustomer'),
    path('getStock/',getStock,name='getStock'),
    path('forgotpass/',forgotpass,name='forgotpass'),
    path('forgotpass2/',forgotpass2,name="forgotpass2"),
    path('', lambda request: redirect('/login/')),
]

urlpatterns += static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT)

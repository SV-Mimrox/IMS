from django.db import models

# Create your models here.
class AdminUser(models.Model):
    admName = models.CharField(max_length=100)
    admEmail = models.EmailField()
    admPassword = models.CharField(max_length=100)
    admPhoto = models.ImageField(upload_to='uploads/', null = True)
    admContact = models.CharField(max_length=15, null = True)
    admStatus = models.BooleanField(default=True)
    admOtp = models.CharField(max_length=100, null = True)

class Category(models.Model):
    catName = models.CharField(max_length=255,blank=False, null=False)
    catStatus = models.BooleanField(default=True)

class Inventory(models.Model):
    invName = models.CharField(max_length=255, unique = True)
    invQuantity = models.IntegerField(default=0)
    Category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)

class Suppliers(models.Model):
    supName = models.CharField(max_length=255)
    supContact = models.CharField(max_length=12)
    supEmail = models.CharField(max_length=20)
    supAddress = models.TextField(max_length=120)
    supGstNo = models.CharField(max_length=200)
    supBankName = models.TextField(max_length=200,null=True,blank=True)
    supBankAccountNo = models.TextField(max_length=200,null=True,blank=True)
    supBankIfscCode = models.TextField(max_length=200,null=True,blank=True)


class Purchase(models.Model):
    purDate = models.DateField(auto_now_add=True)
    Suppliers = models.ForeignKey(Suppliers, on_delete=models.CASCADE)
    BillNo = models.IntegerField(default=0,null=True)
    purPoNo = models.TextField(default=0,null=True)
    purPoDate = models.DateField(null = True, blank = True)
    purTotalPrice = models.IntegerField(default=0,null=True)

class PurchaseItem(models.Model):
    BillNo = models.IntegerField(null=True, default=0)
    Inventory = models.ForeignKey(Inventory,on_delete=models.CASCADE)
    piPrice = models.IntegerField(null=True, default=0)
    piQty = models.IntegerField(null=True, default=0)
    piTotalPrice = models.IntegerField(null=True, default=0)

class Customer(models.Model):
    cstName = models.CharField(max_length=250)
    cstContact = models.TextField(max_length = 12 )
    cstEmail = models.EmailField(max_length=50)
    cstAddress = models.TextField(max_length=120)
    cstGstNo = models.CharField(max_length=200)

class Sales(models.Model):
    slmBillNo = models.IntegerField(null=True, default=0)
    slmDate = models.DateField(auto_now_add=True)
    Customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True)
    slmTotalPrice = models.IntegerField(null=True, default=0)

class SalesDetails(models.Model):
    BillNo = models.IntegerField(null=True, default=0)
    Inventory = models.ForeignKey(Inventory,on_delete=models.CASCADE)
    sldPrice = models.IntegerField(null=True, default=0)
    sldQty = models.IntegerField(null=True, default=0)
    sldTotalPrice = models.IntegerField(null=0,default=0)

# class Purchase(models.Model):

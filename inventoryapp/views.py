from django.shortcuts import render,redirect
from django.contrib.auth.views import LoginView
from .views import *
from .models import *
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from django.core.mail import send_mail
import random

def login(request):
    if 'id' in request.session:
        return redirect('/dashboard')
    if request.method == "POST":
        email = request.POST.get('email')
        pwd = request.POST.get('password')
        user = AdminUser.objects.filter(admEmail=email,admPassword=pwd).first()
        if user:
            request.session['name']=user.admName
            request.session['id']=user.id
            request.session['image']=user.admPhoto.url
            return redirect('/dashboard')           
        else:
            print("Not Exist")
    else:
        print("Invalid")
    return render(request,"login.html")

def logout(request):
    request.session.flush()
    return redirect('/login')

def forgotpass(request):
    if request.method == "POST":
        email = request.POST.get('email')
        userInfo = AdminUser.objects.filter(admEmail=email).first()
        print("user info")
        print(userInfo)
        if userInfo is not None:
            otp = random.randint(111111,999999)
            request.session['aId']=userInfo.id
            userInfo.admOtp = otp
            userInfo.save()
            send_mail(
                'Reset Password OTP',
                f'OTP for reset password is: {otp}',
                'princepatel2103@gnu.ac.in',              # From
                [email]
            )
            return redirect('/forgotpass2/')
        else:
            errorMsg = "Invalid Email Address"
            return render(request,"forgotpass.html",{"errorMsg":errorMsg})
    return render(request,"forgotpass.html")

def forgotpass2(request):
    if request.method == "POST":
        otpNo = request.POST.get("otpNo")
        pwd = request.POST.get("np")
        cpwd = request.POST.get("rnp")
        uid = AdminUser.objects.filter(id=request.session.get("aId")).first()
        if uid is not None:
            if otpNo == uid.admOtp:
                if pwd == cpwd:
                    uid.admPassword = pwd
                    uid.admOtp=""
                    uid.save()
                    del request.session['aId']
                    request.session.modified = True
                    return redirect("/login/")
                else:
                    errorMsg = "Password and Confirm Password does not match"
                    return render(request,"forgotpass2.html", {"errorMsg":errorMsg})
            else:
                errorMsg = "Invalid Otp."
                return render(request,"forgotpass2.html", {"errorMsg":errorMsg})
        else:
            errorMsg = "Otp is expire. Please try again."
            return render(request,"forgotpass2.html", {"errorMsg":errorMsg})
    return render(request,"forgotpass2.html")

def dashboard(request):
    name = request.session.get("name")
    sup = Suppliers.objects.count()
    cus = Customer.objects.count()
    pur = Purchase.objects.all().aggregate(Sum('purTotalPrice'))
    sls = Sales.objects.all().aggregate(Sum('slmTotalPrice'))
    cat = Category.objects.all()
    
    today = timezone.now()   # 1 week sales data
    week_ago = today - timedelta(days=7)  #1 week sales data

    # Sales Data
    data = Sales.objects.filter(slmDate__gte=week_ago).order_by('-slmDate') #1 week sales data
    sales_data = []
    for p in data:
        total_qty = SalesDetails.objects.filter(BillNo = p.slmBillNo).aggregate(Sum('sldQty'))
        if total_qty is None:
            total_qty = 0
        sales_data.append({
            'sales':p,
            'total_qty':total_qty
        })

    #Purchase data
    pdata = Purchase.objects.all()
    purchase_data=[]
    for p in pdata:
        total_qty = PurchaseItem.objects.filter(BillNo=p.BillNo).aggregate(Sum('piQty'))
        if total_qty is None:
            total_qty = 0
        purchase_data.append({
            'purchase':p,
            'total_qty':total_qty
        })

    if name:
        print("Exist")
    else:
        return redirect("/login")
    return render(request,"dashboard.html", {"suppliers":sup, "customers": cus, "purchase":pur, "sales":sls,"sal":sales_data,"pData":purchase_data,"category":cat})


def category(request):
    data = Category.objects.all()
    return render(request,"category.html",{"categories":data})

def addcategory(request):
    if request.method == "POST":
        name = request.POST.get("catName")
        if Category.objects.filter(catName=name).exists():
            return render(request, 'addcategory.html', {'error': 'Name already exists.'})
        data = Category(catName=name)
        data.save()
        return redirect('/category/')
        print("Success")
    return render(request,"addcategory.html")


def editcategory(request,id):
    if request.method=="POST":
        updateData = Category.objects.get(id=id)
        if updateData:
            updateData.catName = request.POST.get("catName")
            if request.POST.get("catStatus") == "on":
                updateData.catStatus=True
            else:
                updateData.catStatus=False
            updateData.save()
            return redirect('/category/')
    data = Category.objects.get(id=id)
    print(data)
    return render(request,"editcategory.html",{"category":data})

def deletecategory(request):
    if request.method == "POST":
        a = request.POST.get("deleteId")
        data = Category.objects.filter(id=a)
        data.delete()
    return redirect("/category/")

def inventory(request):
    Inventory.objects.all()
    data = Inventory.objects.all()
    return render(request,"inventory.html",{"inventory":data})

def addinventory(request):
    categories = Category.objects.all()
    if request.method == "POST":
        name = request.POST.get("invName")  #invName same as addinventory form 
        Quantity = request.POST.get("invQuantity") #invQuantity same as addinventory form
        catId = request.POST.get("Category_id")
        print(f"Name: {name}, Quantity: {Quantity}, Category ID: {catId}")  # Debugging

        if name and Quantity and catId:  # Ensure no empty values
            item = Inventory(invName=name, invQuantity=int(Quantity), Category_id=catId)
            item.save()
            print("Inventory item added!")
            return redirect("/inventory/")
        else:
            print("Missing form data!") 
    return render(request,"addinventory.html",{"categories":categories})

def editinventory(request,id):
    categories = Category.objects.all()
    if request.method == "POST":
        updateData = Inventory.objects.get(id=id)  
        if updateData:
            updateData.invName = request.POST.get("invName") 
            updateData.invQuantity = request.POST.get("invQuantity")
            updateData.Category_id = request.POST.get("Category_id")
        updateData.save()  
        return redirect("/inventory/")  
    data = Inventory.objects.get(id=id)
    print(data)
    return render(request,"editinventory.html",{"inventory":data,"categories":categories})


def deleteinventory(request):
    if request.method == "POST":
        a = request.POST.get("deleteId")
        data = Inventory.objects.filter(id=a)
        data.delete()
    return redirect("/inventory/")


def suppliers(request):
    data = Suppliers.objects.all()
    return render(request,"suppliers.html",{"suppliers": data})

def addsuppliers(request):
    print("request")
    if request.method == "POST":

        name = request.POST.get("supName")   # This supName is get from the html form name
        Contact = request.POST.get("supContact")
        email = request.POST.get("supEmail")
        address = request.POST.get("supAddress")
        GST = request.POST.get("supGstNo")
        BankName = request.POST.get("supBankName")
        BankAccountNumber = request.POST.get("supBankAccountNumber")
        BankIFSCCode = request.POST.get("supBankIFSC")
        data = Suppliers(supName=name,supContact=Contact,supEmail=email,supAddress=address,supGstNo=GST,supBankName=BankName,supBankAccountNo= BankAccountNumber, supBankIfscCode = BankIFSCCode)
        data.save()
        return redirect('/suppliers/')
    print("testing")
    return render(request,"addsupplier.html")


def editsupplier(request,id):                                                         
    if request.method == "POST":
        updateData = Suppliers.objects.get(id=id)
        if updateData:
            updateData.supName = request.POST.get("supName")
            updateData.supContact = request.POST.get("supContact")     #updateData.supName is same as model name (supName)
            updateData.supEmail = request.POST.get("supEmail")
            updateData.supAddress = request.POST.get("supAddress")
            updateData.supGstNo = request.POST.get("supGstNo")
            updateData.supBankName = request.POST.get("supBankName")
            updateData.supBankAccountNo = request.POST.get("supBankAccountNumber")
            updateData.supBankIfscCode = request.POST.get("supBankIFSC")
            updateData.save()
        return redirect("/suppliers/")
    data = Suppliers.objects.get(id=id)
    print(data)
    return render(request,"editsupplier.html",{"suppliers":data})

def deletesuppliers(request):
    if request.method == "POST":
        a = request.POST.get("deleteId")
        data = Suppliers.objects.filter(id=a) # Suppliers name same as models.py
        data.delete()
    return redirect("/suppliers/")


def purchaselist(request):
    data = Purchase.objects.all()
    purchase_data=[]
    for p in data:
        total_qty = PurchaseItem.objects.filter(BillNo=p.BillNo).aggregate(Sum('piQty'))
        if total_qty is None:
            total_qty = 0
        purchase_data.append({
            'purchase':p,
            'total_qty':total_qty
        })
    return render(request,"purchaselist.html",{"purchase":purchase_data})

def newpurchase(request):
    # Purchase.objects.all().delete()
    # PurchaseItem.objects.all().delete()
    sup = Suppliers.objects.all()
    inv = Inventory.objects.all()
    if request.method == "POST":    
        supId = request.POST.get("supplierId")
        poNo = request.POST.get("poNo")
        poDate = request.POST.get("poDate")
        totalRecord = Purchase.objects.count()
        billNo = totalRecord + 1
        purchaseData = Purchase(Suppliers_id = supId,BillNo = billNo, purPoNo=poNo, purPoDate=poDate)
        purchaseData.save()
        totalPrice=0
        index=0
        while f'inventory[{index}][name]' in request.POST:
            inv_id = request.POST.get(f'inventory[{index}][name]')
            inv_qty = request.POST.get(f'inventory[{index}][quantity]')
            inv_price = request.POST.get(f'inventory[{index}][price]')
            inv_total = float(inv_price) * int(inv_qty)
            totalPrice = totalPrice + inv_total
            inventoryData = Inventory.objects.filter(id = inv_id).first()
            if inventoryData is not None:
                inventoryData.invQuantity = inventoryData.invQuantity + int(inv_qty)
                inventoryData.save()
            itemData = PurchaseItem(BillNo=billNo,Inventory_id=int(inv_id),piPrice=inv_price,piQty=inv_qty,piTotalPrice=inv_total)  
            itemData.save()
            index += 1
        purchaseData.purTotalPrice = totalPrice
        purchaseData.save()
        return redirect("/purchaselist/")
    return render(request,"newpurchase.html",{"suppliers":sup,"inventory":inv})

def purchasebill(request,id):
    pData = Purchase.objects.filter(id=id).first()
    cgst = (pData.purTotalPrice * 9) / 100
    sgst = (pData.purTotalPrice * 9) / 100
    total = pData.purTotalPrice + (cgst+sgst)
    if pData is not None:
        pItems = PurchaseItem.objects.filter(BillNo=pData.BillNo)
    
    return render(request,"purchasebill.html",{"pData":pData,"pItems":pItems,"cgst":cgst,"sgst":sgst,"total":total})


def deletepurchase(request):
    id = request.POST.get("deleteId")
    pData = Purchase.objects.filter(id=id).first()
    if pData is not None:
        billNo = pData.BillNo
        iData = PurchaseItem.objects.filter(BillNo = billNo).all().delete()
        pData.delete()

    return redirect("/purchaselist/")

def saleslist(request):
    data = Sales.objects.all()
    sales_data = []
    for p in data:
        total_qty = SalesDetails.objects.filter(BillNo = p.slmBillNo).aggregate(Sum('sldQty'))
        if total_qty is None:
            total_qty = 0
        sales_data.append({
            'sales':p,
            'total_qty':total_qty
        })
    return render(request,"saleslist.html",{"sales":sales_data})

def salesbill(request,id):
    sData = Sales.objects.filter(id=id).first()
    cgst = (sData.slmTotalPrice * 9) / 100
    sgst = (sData.slmTotalPrice * 9) / 100
    total = sData.slmTotalPrice + (cgst+sgst)
    if sData is not None:
        sItems = SalesDetails.objects.filter(BillNo=sData.slmBillNo)
    return render(request,"salebill.html", {"sData":sData,"sItems":sItems,"cgst":cgst,"sgst":sgst,"total":total})

def newsale(request):
    
    inv = Inventory.objects.all()
    cus = Customer.objects.all()
    if request.method =="POST":
        # name = request.POST.get('customerName')
        # contactNo = request.POST.get('customerContact')
        # email = request.POST.get("customerEmail")
        # address = request.POST.get("customerAddress")
        # gstNo = request.POST.get('customerGSTNo')
        cstId = request.POST.get("customerId")
        totalRecord = Sales.objects.count()
        billNo = totalRecord + 1
        salesData = Sales(slmBillNo=billNo, Customer_id=cstId)
        salesData.save()
        totalPrice=0
        index=0
        while f'inventory[{index}][name]' in request.POST:
            inv_id = request.POST.get(f'inventory[{index}][name]')
            inv_qty = request.POST.get(f'inventory[{index}][quantity]')
            inv_price = request.POST.get(f'inventory[{index}][price]')
            inv_total = float(inv_price) * int(inv_qty)
            totalPrice = totalPrice + inv_total
            inventoryData = Inventory.objects.filter(id = inv_id).first()
            if inventoryData is not None:
                inventoryData.invQuantity = inventoryData.invQuantity - int(inv_qty)
                inventoryData.save()
            itemData = SalesDetails(BillNo=billNo,Inventory_id=int(inv_id),sldPrice=inv_price,sldQty=inv_qty,sldTotalPrice=inv_total)
            itemData.save()
            index += 1
        salesData.slmTotalPrice = totalPrice
        salesData.save()
        return redirect("/saleslist/")
    return render(request,"newsale.html",{"inventory":inv,"customers":cus})

def deletesales(request):
    id = request.POST.get("deleteId")
    pData = Sales.objects.filter(id=id).first()
    if pData is not None:
        billNo = pData.slmBillNo
        iData = SalesDetails.objects.filter(BillNo = billNo).all().delete()
        pData.delete()

    return redirect("/saleslist/")


def profile(request):
    userId = request.session.get('id')
    user = AdminUser.objects.filter(id=userId).first()
    if request.method=="POST":
        photo = request.FILES.get("photo")
        name = request.POST.get("name")
        email = request.POST.get("email")
        contact = request.POST.get("contact")
        password = request.POST.get("newpassword")
        if password != "":
           user.admPassword=password
        user.admName = name
        user.admEmail = email
        user.admContact=contact
        if photo is not None:
            user.admPhoto = photo
        user.save()
        return redirect("/profile/")
    
    return render(request,"profile.html",{"user":user})

def searchcategory(request):
    if request.method == "POST":
        searchtext = request.POST.get('txtSearch')
        data = Category.objects.filter(catName__icontains=searchtext)
        return render(request,"category.html",{"categories":data})

# Create your views here.


# For Customer Field is here

def customer(request):
    data = Customer.objects.all()  # In this Customer same as model.py name
    return render(request,"customer.html", {"customers":data})

def addcustomer(request):
    if request.method == "POST":

        name = request.POST.get("cstName")   # This supName is get from the html form name
        Contact = request.POST.get("cstContact")
        email = request.POST.get("cstEmail")
        address = request.POST.get("cstAddress")
        GST = request.POST.get("cstGstNo")
        data = Customer(cstName=name,cstContact=Contact,cstEmail=email,cstAddress=address,cstGstNo=GST)
        data.save()
        return redirect('/customer/')
    return render(request,"addcustomer.html")

def editcustomer(request,id): 
    if request.method == "POST":
        updateData = Customer.objects.get(id=id)  
        if updateData:
            updateData.cstName = request.POST.get("cstName")
            updateData.cstContact = request.POST.get("cstContact")
            updateData.cstEmail = request.POST.get("cstEmail")
            updateData.cstAddress = request.POST.get("cstAddress")
            updateData.cstGstNo = request.POST.get("cstGstNo")
            updateData.save()
            return redirect("/customer/")
    data = Customer.objects.get(id=id)
    print(data)
    return render(request,"editcustomer.html",{"customer":data})

def deletecustomer(request):
     if request.method == "POST":
        a = request.POST.get("deleteId")
        data = Customer.objects.filter(id=a)
        data.delete()
        return redirect("/customer/")
    
def getStock(request):
    data = Inventory.objects.all()
    stockData=[]
    for d in data:
        stockData.append({
            'itemName':d.invName,
            'itemStock':d.invQuantity,
            'category':d.Category.catName
        })
    return JsonResponse({"stockData":stockData})
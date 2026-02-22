from django.shortcuts import render,redirect,HttpResponse
from . models import *
from django. contrib import messages
from shop.form import CustomuserForm
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from django.http import JsonResponse
import json
from django.shortcuts import get_object_or_404



def home(request):
    products=Product.objects.filter(trending=1)
    # For each product, we need to get the category name for the URL
    items_with_category = []
    for product in products:
        items_with_category.append({
            'product': product,
            'category_name': product.Category.name
        })
    return render(request,'shop/index.html',{"items": items_with_category})

def logout_page(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request,"Logout Successfully")
    return redirect("/")    

def login_page(request):
    if request.user.is_authenticated:
        return redirect("/")
    else:
        if request.method=='POST':
            name=request.POST.get('username')
            pwd=request.POST.get('password')
            user=authenticate(request,username=name,password=pwd)
            if user is not None:
                login(request,user)
                messages.success(request,"Logged in Successfully")
                return redirect("/")
            else:
                messages.error(request,"Invalid user Name or Password")
                return redirect("/login")
        return render(request,"shop/login.html")

def register(request):
    if request.method == 'POST':
        form = CustomuserForm(request.POST)
        if form.is_valid():
            form.save()
            
            messages.success(request, "Registration successful.")
            return redirect('/login')
        else:
            messages.error(request, "Unsuccessful registration. Invalid information.")
    else:
        form = CustomuserForm()
    return render(request, 'shop/register.html', {'form': form})


def collections(request):
    category=Category.objects.filter(status=0)
    return render(request,'shop/collections.html',{"items":category})


def collectionview(request,name):
    if(Category.objects.filter(name=name,status=0)):
        Products=Product.objects.filter(Category__name=name)
        return render(request,'shop/products/index.html',{"items":Products,"category_name":name})
    else:
        messages.warning(request,"No Such Category Found")
        return redirect('collections')

def product_detail(request,cname,pname):
    if(Category.objects.filter(name=cname,status=0)):
        if(Product.objects.filter(name=pname,status=0)):
            Products=Product.objects.filter(name=pname,status=0).first()
            feedbacks = Feedback.objects.filter(product=Products).order_by('-created_at')
            return render(request,"shop/products/product_details.html",{"products":Products, "category_name": cname, "feedbacks": feedbacks})
    else:
        messages.error(request,"No Such Category Found")
        return redirect("collection")

def add_to_cart(request):
    if request.headers.get('X-requested-with')=='XMLHttpRequest':
        if request.user.is_authenticated:
            data=json.load(request)
            product_qty=data['product_qty']
            product_id=data['pid']
            # print(request.user.id)
            product_status=Product.objects.get(id=product_id)
            if product_status:
                if Cart.objects.filter(user=request.user, product_id=product_id):
                    return JsonResponse({'status':'Product Already in The Cart'},status=200)
                else:
                    if product_status.quantity>=product_qty:
                        Cart.objects.create(user=request.user, product_id=product_id, product_qty=product_qty)
                        return JsonResponse({'status':'Product Added Successfully'},status=200)
                    else:
                        return JsonResponse({'status':'Product Stock Not Available'},status=200)
        else:
            return JsonResponse({'status':'login to Add Cart'},status=200)
    else:
        return JsonResponse({'status':'Invalid Access'},status=200)

    



def cart_page(request):
    if request.user.is_authenticated :
        cart=Cart.objects.filter(user=request.user).select_related('product')
        return render(request,"shop/cart.html",{"cart":cart})
    else:
        return redirect("/")

def remove_from_cart(request, cart_id):
    if request.user.is_authenticated:
        try:
            cart_item = Cart.objects.get(id=cart_id, user=request.user)
            cart_item.delete()
            messages.success(request, "Item removed from cart successfully")
        except Cart.DoesNotExist:
            messages.error(request, "Item not found in cart")
        return redirect('cart')
    else:
        return redirect("/")
    
        
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.http import HttpResponseRedirect

def fav_page(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_id = data.get('pid')
            
            if not request.user.is_authenticated:
                return JsonResponse({'status': 'error', 'message': 'Please login to add items to wishlist'})
            
            if product_id:
                product = Product.objects.get(id=product_id)
                
                # Check if product already in wishlist
                fav_page, created = Wishlist.objects.get_or_create(
                    user=request.user,
                    Product=product
                )
                
                if created:
                    return JsonResponse({'status': 'success', 'message': 'Product added to wishlist successfully'})
                else:
                    return JsonResponse({'status': 'info', 'message': 'Product already in wishlist'})
            else:
                return JsonResponse({'status': 'error', 'message': 'Invalid product data'})
                
        except Product.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Product not found'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

@login_required
@require_http_methods(["GET", "POST"])
def buy_now(request):
    if request.method == "GET":
        # Redirect to home or product page if accessed directly
        return HttpResponseRedirect(reverse('home'))
    elif request.method == "POST":
        product_id = request.POST.get('product_id')
        buyer_name = request.POST.get('buyer_name')
        buyer_email = request.POST.get('buyer_email')
        buyer_address = request.POST.get('buyer_address')
        buyer_phone = request.POST.get('buyer_phone')
        quantity = request.POST.get('quantity')
        payment_method = request.POST.get('payment_method')

        product = get_object_or_404(Product, id=product_id)

        # Basic validation
        if not all([buyer_name, buyer_email, buyer_address, buyer_phone, quantity, payment_method]):
            messages.error(request, "Please fill in all required fields.")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))

        try:
            quantity = int(quantity)
            if quantity < 1 or quantity > product.quantity:
                messages.error(request, "Invalid quantity selected.")
                return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))
        except ValueError:
            messages.error(request, "Invalid quantity value.")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))

        # Here you would integrate with a payment gateway or process payment
        # For now, we simulate successful payment and order creation

        # Reduce product quantity
        product.quantity -= quantity
        product.save()

        # You can create an Order model to save order details, skipped here for brevity

        messages.success(request, "Product purchased successfully")
        # return JsonResponse({'status': 'success', 'message': 'Product purchased successfully'})
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))

@login_required
@require_http_methods(["POST"])
def submit_feedback(request):
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'error', 'message': 'Authentication required'}, status=403)

    product_id = request.POST.get('product_id')
    rating = request.POST.get('rating')
    comment = request.POST.get('comment', '')

    if not product_id or not rating:
        return JsonResponse({'status': 'error', 'message': 'Missing required fields'}, status=400)

    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Product not found'}, status=404)

    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            return JsonResponse({'status': 'error', 'message': 'Invalid rating value'}, status=400)
    except ValueError:
        return JsonResponse({'status': 'error', 'message': 'Invalid rating value'}, status=400)

    Feedback.objects.create(user=request.user, product=product, rating=rating, comment=comment)

    return JsonResponse({'status': 'success', 'message': 'Feedback submitted successfully'})
   

   


   


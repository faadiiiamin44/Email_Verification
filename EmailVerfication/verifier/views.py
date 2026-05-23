import random
from django.shortcuts import render , redirect
from django.core.mail import send_mail
from django.core.validators import validate_email # Import this
from django.core.exceptions import ValidationError # Import this
from django.contrib import messages  # Import the messages framework
from django.conf import settings
from .models import UserOTP

def email_verf(request):
    if request.method == "POST":
        email = request.POST.get('email')
        
        # --- Step 1: Validate the Email ---
        try:
            validate_email(email) # This checks if the email format is correct
        except ValidationError:
            # If the email is wrong, return the page with an error message
            return render(request, 'index.html', {'error': 'Please enter a valid email address!'})

        # --- Step 2: If valid, proceed with OTP logic ---
        code = str(random.randint(100000, 999999))
        
        # Save to Database
        UserOTP.objects.create(email=email, otp_code=code)
        
        # Send Email
        try:
            subject = 'Your Verification Code'
            message = f'Your OTP is: {code}'
            send_mail(subject, message, settings.EMAIL_HOST_USER, [email])
            return render(request, 'verify.html', {'msg': f'Code sent to {email}'})
        except Exception as e:
            return render(request, 'index.html', {'error': 'Failed to send email. Check your connection.'})

    return render(request, 'index.html')





from django.shortcuts import render, redirect
from django.contrib import messages
from .models import UserOTP

def verify_code(request):
    if request.method == "POST":
        email = request.POST.get('email')
        user_code = request.POST.get('otp_code')
        
        # Validate inputs
        if not email or not user_code:
            messages.error(request, "Please provide both email and verification code.")
            return render(request, 'verify.html', {'email': email})

        # Fetch the LATEST code for this email from the database
        otp_record = UserOTP.objects.filter(email=email).order_by('-created_at').first()

        if otp_record:
            # Check if the code matches what the user typed
            if otp_record.otp_code == user_code:
                
                # --- SUCCESS LOGIC ---
                messages.success(request, f"Congratulations! {email} has been verified successfully.")
                
                # Delete the code so it can't be reused
                otp_record.delete() 
                
                # Redirect back to home page with success message
                return redirect('email_verf') 
            
            else:
                # --- WRONG CODE LOGIC ---
                # Show error message
                error_message = f"Invalid verification code. You entered '{user_code}' but the correct code is {otp_record.otp_code}"
                messages.error(request, "The code you entered is incorrect. Please try again.")
                
                # Pass both email and error to template
                return render(request, 'verify.html', {
                    'email': email,
                    'error': error_message  # This will show in your template
                })
        
        else:
            # --- NO RECORD FOUND ---
            messages.warning(request, "No verification request found for this email.")
            return render(request, 'verify.html', {
                'email': email,
                'error': 'No OTP request found for this email. Please go back and request a new code.'
            })

    # If it's a GET request, just show the verification form
    return render(request, 'verify.html')
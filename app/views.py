from django.shortcuts import render,redirect,get_object_or_404
from . models import *
from django.contrib import messages
import datetime
from django.db.models import Q
from django.db import connection
from django.db.models import Sum, Count
from django.conf import settings
from django.utils import timezone
import os
from cryptography.fernet import Fernet
import random  
import string  
def public_key(length):  
    sample_string = 'd0LW25jG8feETs4WWpeCUA4AU1oPj7lAcCtKB1Cmuso=' # define the specific string  
    # define the condition for random string  
    result = ''.join((random.choice(sample_string)) for x in range(length))  
    return result 
def private_key(length):  
    sample_string = 'd0LW25jG8feETs4WWpeCUA4AU1oPj7lAcCtKB1Cmuso=' # define the specific string  
    # define the condition for random string  
    result = ''.join((random.choice(sample_string)) for x in range(length))  
    return result 
import datetime
def home(request):
	return render(request,'index.html',{})
def register(request):
	if request.method == 'POST':
		username = request.POST.get('username')
		address = request.POST.get('address')
		mobile= request.POST.get('mobile')
		email = request.POST.get('email')
		password = request.POST.get('password')
		fname = request.POST.get('fname')
		lname = request.POST.get('lname')
		country = request.POST.get('country')
		city = request.POST.get('city')
		zip = request.POST.get('zip')
		user_type = request.POST.get('user_type')
		crt = Register_Detail.objects.create(username=username,
		address=address,mobile=mobile,password=password,email=email,fname=fname,lname=lname,
		city=city,country=country,zip=zip,user_type=user_type)
		if crt:
			messages.success(request,'Registered Successfully')
	return render(request,'register.html',{})
def user_login(request):
	if request.session.has_key('username'):
		return redirect("user_dashboard")
	else:
		if request.method == 'POST':
			username = request.POST.get('username')
			password =  request.POST.get('password')
			user_type = request.POST.get('user_type')
			post = Register_Detail.objects.filter(username=username,user_type=user_type,password=password)
			if post:
				username = request.POST.get('username')
				request.session['username'] = username
				request.session['user_type']=user_type
				a = request.session['username']
				sess = Register_Detail.objects.only('id').get(username=a).id
				request.session['user_id']=sess
				return redirect("user_dashboard")
			else:
				messages.success(request, 'Invalid Username or Password')
	return render(request,'login.html',{})
def user_dashboard(request):
	if request.session.has_key('username'):
		return render(request,'user_dashboard.html',{})
	else:
		return render(request,'login.html',{})
def logout(request):
	try:
		del request.session['username']
		del request.session['user_id']
	except:
		pass
	return render(request, 'login.html', {})
def aa_login(request):
	if request.session.has_key('aa'):
		return redirect("aa_dashboard")
	else:
		if request.method == 'POST':
			username = request.POST.get('username')
			password =  request.POST.get('password')
			post = AA_Login.objects.filter(username=username,password=password)
			if post:
				username = request.POST.get('username')
				request.session['aa'] = username
				a = request.session['aa']
				sess = AA_Login.objects.only('id').get(username=a).id
				request.session['aa_id']=sess
				return redirect("aa_dashboard")
			else:
				messages.success(request, 'Invalid Username or Password')
	return render(request,'aa_login.html',{})
def aa_dashboard(request):
	if request.session.has_key('aa'):
		return render(request,'aa_dashboard.html',{})
	else:
		return render(request,'aa_login.html',{})
def aa_logout(request):
	try:
		del request.session['aa']
		del request.session['aa_id']
	except:
		pass
	return render(request, 'aa_login.html', {})
def cua_login(request):
	if request.session.has_key('cua'):
		return redirect("cua_dashboard")
	else:
		if request.method == 'POST':
			username = request.POST.get('username')
			password =  request.POST.get('password')
			post = CUA_Login.objects.filter(username=username,password=password)
			if post:
				username = request.POST.get('username')
				request.session['cua'] = username
				a = request.session['cua']
				sess = CUA_Login.objects.only('id').get(username=a).id
				request.session['cua_id']=sess
				return redirect("cua_dashboard")
			else:
				messages.success(request, 'Invalid Username or Password')
	return render(request,'cua_login.html',{})
def cua_dashboard(request):
	a = File_Request.objects.all()
	return render(request,'cua_dashboard.html',{'b':a})
	
def cua_logout(request):
	try:
		del request.session['cua']
		del request.session['cua_id']
	except:
		pass
	return render(request, 'cua_login.html', {})
def upload_file(request):
	if request.session.has_key('username'):
		uid = request.session['user_id']
		user_id = Register_Detail.objects.get(id=int(uid))
		if request.method == 'POST':
			name = request.POST.get('name')
			notes = request.POST.get('notes')
			a = request.FILES['file']
			crt = Upload_File.objects.create(user_id=user_id,name=name,notes=notes,
			file=a)
			if crt:
				messages.success(request, 'File Uploaded to Cloud.')
				cursor = connection.cursor()
				sql='''select  f.file,f.id from app_upload_file as f order by f.id DESC'''
				post = cursor.execute(sql)
				row = cursor.fetchone()
				a = str(row[0])
				b = str(row[1])
				directory = os.getcwd()
				file_name = directory+"/media/"
				img = file_name+a
				class Encryptor():
					
					def key_create(self):
						key = Fernet.generate_key()
						return key

					def key_write(self, key, key_name):
						with open(key_name, 'wb') as mykey:
							mykey.write(key)

					def key_load(self, key_name):
						with open(key_name, 'rb') as mykey:
							key = mykey.read()
						return key


					def file_encrypt(self, key, original_file, encrypted_file):
						
						f = Fernet(key)

						with open(original_file, 'rb') as file:
							original = file.read()

						encrypted = f.encrypt(original)

						with open (encrypted_file, 'wb') as file:
							file.write(encrypted)

					def file_decrypt(self, key, encrypted_file, decrypted_file):
						
						f = Fernet(key)

						with open(encrypted_file, 'rb') as file:
							encrypted = file.read()

						decrypted = f.decrypt(encrypted)

						with open(decrypted_file, 'wb') as file:
							file.write(decrypted)

				encryptor=Encryptor()

				mykey=encryptor.key_create()

				encryptor.key_write(mykey, file_name+a+'.key')

				loaded_key=encryptor.key_load(file_name+a+'.key')

				encryptor.file_encrypt(loaded_key, img, file_name+'enc_'+a)
				encryptor.file_decrypt(loaded_key, file_name+'enc_'+a, file_name+'dec_'+a)
		return render(request,'upload_file.html',{})
	else:
		return render(request,'index.html',{})
def files(request):
	if request.session.has_key('username'):
		uid = request.session['user_id']
		a = Upload_File.objects.filter(user_id=int(uid))
		return render(request,'files.html',{'b':a})
	else:
		return render(request,'index.html',{})
def delete(request,pk):
	if request.session.has_key('username'):
		uid = request.session['user_id']
		a = Upload_File.objects.filter(id=pk).delete()
		return redirect('files')
	else:
		return render(request,'index.html',{})
def search_file(request):
	if request.session.has_key('username'):
		uid = request.session['user_id']
		if request.method == 'GET':
			name = request.GET.get('search')
			a = Upload_File.objects.filter(name=name)
			return render(request,'search_file.html',{'b':a})
		return render(request,'search_file.html',{})
	else:
		return render(request,'index.html',{})
def all_users(request):
	if request.session.has_key('aa'):
		uid = request.session['aa_id']
		a = Register_Detail.objects.all()
		return render(request,'all_users.html',{'b':a})
	else:
		return render(request,'index.html',{})
def send_request(request,pk):
	if request.session.has_key('username'):
		uid = request.session['user_id']
		file_id = Upload_File.objects.get(id=pk)
		user_id = Register_Detail.objects.get(id=int(uid))
		a = File_Request.objects.create(file_id=file_id,user_id=user_id,status='Pending')
		return redirect('requested_file')
	else:
		return render(request,'index.html',{})
def requested_file(request):
	if request.session.has_key('username'):
		uid = request.session['user_id']
		a = File_Request.objects.filter(user_id=int(uid))
		return render(request,'requested_file.html',{'b':a})
	else:
		return render(request,'index.html',{})
def send_key(request):
	if request.session.has_key('aa'):
		uid = request.session['aa_id']
		a = File_Request.objects.all()
		return render(request,'send_key.html',{'b':a})
	else:
		return render(request,'index.html',{})
def generate_aakey(request,pk):
	if request.session.has_key('aa'):
		uid = request.session['aa_id']
		pkey = public_key(20)
		b = private_key(25)
		a = File_Request.objects.filter(status='Pending',id=pk).update(status='Second',
		public_key=pkey,private_key=b)
		return redirect('send_key')
	else:
		return render(request,'index.html',{})
def generate_cuakey(request,pk):
	if request.session.has_key('cua'):
		uid = request.session['cua_id']
		pkey = public_key(20)
		b = private_key(25)
		a = File_Request.objects.filter(status='Second',id=pk).update(status='Send',
		cua_public_key=pkey,cua_private_key=b)
		return redirect('cua_dashboard')
	else:
		return render(request,'index.html',{'b':a})
def download_file(request,pk):
	if request.session.has_key('username'):
		uid = request.session['user_id']
		if request.method == 'POST':
			pkey = request.POST.get('pkey')
			prkey =  request.POST.get('prkey')
			cpkey = request.POST.get('cpkey')
			cskey = request.POST.get('cskey')
			detail = File_Request.objects.filter(cua_public_key=cpkey,cua_private_key=cskey,public_key=pkey,private_key=prkey,id=pk)
			if detail:
				return render(request,'download_file.html',{'b':detail,'pk':pk})
			else:
				messages.success(request, 'You have entered wrong keys pls check the keys.')
		
		return render(request,'download_file.html',{'pk':pk})
	else:
		return render(request,'index.html',{})
def view_keys(request,pk):
	a = File_Request.objects.filter(id=pk)
	return render(request,'view_keys.html',{'b':a})
	
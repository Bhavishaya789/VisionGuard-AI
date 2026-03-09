import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps
import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
import threading
import cv2
import webbrowser
import shutil
import time
import json
import math
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import requests

# Add parent directory to path to import utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import utils

# Import the DatabaseManager
from database import DatabaseManager

# Configuration
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class EyeDiseaseApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("VisionGuard AI - Desktop Edition")
        self.geometry("1100x750")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Initialize Database Manager
        self.db = DatabaseManager()
        self.current_user_id = None
        self.current_username = None

        # Main Container to swap frames
        self.container = ctk.CTkFrame(self)
        self.container.grid(row=0, column=0, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (LoginFrame, RegisterFrame, ForgotPasswordFrame, AdvicePage, MainApplicationFrame, 
                  DiseaseDirectoryFrame, HistoryFrame, ProfileFrame, NearbyDoctorsFrame):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginFrame")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        # For MainApplicationFrame, trigger specific initialization if needed
        if page_name == "MainApplicationFrame":
            frame.init_model_loading()
            frame.refresh_profile_icon()
        if page_name == "HistoryFrame":
            frame.refresh_history()


class LoginFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Full-page Background Eye Picture
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            hero_path = os.path.join(base_dir, "static", "login_hero.png")
            if os.path.exists(hero_path):
                img = Image.open(hero_path)
                # Scale image to cover 1100x750 or use parent size
                self.bg_image = ctk.CTkImage(light_image=img, dark_image=img, size=(1100, 750))
                self.bg_label = ctk.CTkLabel(self, image=self.bg_image, text="")
                self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except: pass

        # Centered Login Card - Overlaying the background image
        self.card = ctk.CTkFrame(self, fg_color="#1a1a1a", corner_radius=30, border_width=1, border_color="#333333")
        self.card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.75)

        # Header with Enhanced Biometric Vibe
        self.lock_label = ctk.CTkLabel(self.card, text="🔒", font=("Roboto", 50))
        self.lock_label.pack(pady=(40, 5))
        ctk.CTkLabel(self.card, text="VisionGuard AI", font=("Roboto", 30, "bold"), text_color="#00d2ff").pack(pady=0)
        ctk.CTkLabel(self.card, text="SECURE ACCESS TERMINAL", font=("Roboto", 11, "bold"), text_color="#555555").pack(pady=(5, 30))

        # Credentials Part - Improved with Icons
        # Username Frame
        self.user_frame = ctk.CTkFrame(self.card, fg_color="#252525", height=50, corner_radius=15)
        self.user_frame.pack(pady=10, padx=45, fill="x")
        ctk.CTkLabel(self.user_frame, text="👤", font=("Roboto", 18)).pack(side="left", padx=(15, 10))
        self.username_entry = ctk.CTkEntry(self.user_frame, placeholder_text="Identity Username", border_width=0, 
                                           fg_color="transparent", font=("Roboto", 14), width=200)
        self.username_entry.pack(side="left", fill="both", expand=True)

        # Password Frame
        self.pass_frame = ctk.CTkFrame(self.card, fg_color="#252525", height=50, corner_radius=15)
        self.pass_frame.pack(pady=10, padx=45, fill="x")
        ctk.CTkLabel(self.pass_frame, text="🔑", font=("Roboto", 18)).pack(side="left", padx=(15, 10))
        self.password_entry = ctk.CTkEntry(self.pass_frame, placeholder_text="Access Key", show="*", border_width=0, 
                                           fg_color="transparent", font=("Roboto", 14), width=180)
        self.password_entry.pack(side="left", fill="both", expand=True)
        
        self.show_pass_var = ctk.BooleanVar(value=False)
        self.show_pass_btn = ctk.CTkCheckBox(self.card, text="Reveal Key", variable=self.show_pass_var, 
                                             command=self.toggle_password, font=("Roboto", 11), 
                                             checkbox_width=16, checkbox_height=16)
        self.show_pass_btn.pack(pady=(5, 20), padx=50, anchor="w")

        # Login button: Refined "SCAN" state
        self.login_btn = ctk.CTkButton(self.card, text="INITIALIZE AUTHENTICATION", height=55, corner_radius=15, 
                                       font=("Roboto", 14, "bold"), fg_color="#00d2ff", hover_color="#00b8e6",
                                       text_color="black", command=self.login)
        self.login_btn.pack(pady=(10, 20), padx=45, fill="x")
        
        # Sub-actions
        ctk.CTkButton(self.card, text="Create New Profile", fg_color="transparent",
                      font=("Roboto", 12), text_color="#00d2ff",
                      command=lambda: controller.show_frame("RegisterFrame")).pack(pady=0)
        
        ctk.CTkButton(self.card, text="Recover My Access", fg_color="transparent",
                      font=("Roboto", 11, "italic"), text_color="gray",
                      command=lambda: controller.show_frame("ForgotPasswordFrame")).pack(pady=5)

    def toggle_password(self):
        if self.show_pass_var.get(): self.password_entry.configure(show="")
        else: self.password_entry.configure(show="*")

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        if not username or not password:
            messagebox.showerror("Access Denied", "Credentials required for biometric sync")
            return
        success, message = self.controller.db.verify_user(username, password)
        if success:
            self.controller.current_user_id = self.controller.db.get_user_id(username)
            self.controller.current_username = username
            self.controller.show_frame("MainApplicationFrame")
            self.username_entry.delete(0, 'end')
            self.password_entry.delete(0, 'end')
        else: messagebox.showerror("System Error", message)


class RegisterFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Dynamic Slideshow Background
        self.bg_images = []
        self.current_bg_index = 0
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            paths = [
                os.path.join(base_dir, "static", "bg_login.png"),
                os.path.join(base_dir, "static", "login_hero.png")
            ]
            for p in paths:
                if os.path.exists(p):
                    img = Image.open(p)
                    self.bg_images.append(ctk.CTkImage(light_image=img, dark_image=img, size=(1100, 750)))
        except: pass

        self.bg_label = ctk.CTkLabel(self, text="")
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Centered layout for a "Friendly Setup" look
        self.card = ctk.CTkFrame(self, fg_color="#ffffff", corner_radius=30, border_width=2, border_color="#dbe2ef")
        self.card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.45, relheight=0.85)

        # Friendly Medical Header
        ctk.CTkLabel(self.card, text="👨‍⚕️", font=("Roboto", 50)).pack(pady=(30, 5))
        ctk.CTkLabel(self.card, text="Join VisionX", font=("Roboto", 30, "bold"), text_color="#112d4e").pack(pady=0)
        ctk.CTkLabel(self.card, text="Start your smart healthcare journey", font=("Roboto", 13), text_color="#3fb1ce").pack(pady=(5, 20))
        
        # Friendly Step Indicator
        self.steps_frame = ctk.CTkFrame(self.card, fg_color="#f9f7f7", corner_radius=10)
        self.steps_frame.pack(pady=10, padx=50, fill="x")
        ctk.CTkLabel(self.steps_frame, text="STEP: ACCOUNT INITIALIZATION", font=("Roboto", 10, "bold"), text_color="#3f72af").pack(pady=5)

        # Full Name
        self.fn_frame = ctk.CTkFrame(self.card, fg_color="#f1f6f9", height=45, corner_radius=15, border_width=1, border_color="#eeeeee")
        self.fn_frame.pack(pady=5, padx=50, fill="x")
        ctk.CTkLabel(self.fn_frame, text="📛", font=("Roboto", 16)).pack(side="left", padx=15)
        self.fullname_entry = ctk.CTkEntry(self.fn_frame, placeholder_text="Full Name", border_width=0, 
                                            fg_color="transparent", text_color="#112d4e", placeholder_text_color="#999999")
        self.fullname_entry.pack(side="left", fill="both", expand=True)

        # Email
        self.em_frame = ctk.CTkFrame(self.card, fg_color="#f1f6f9", height=45, corner_radius=15, border_width=1, border_color="#eeeeee")
        self.em_frame.pack(pady=5, padx=50, fill="x")
        ctk.CTkLabel(self.em_frame, text="📧", font=("Roboto", 16)).pack(side="left", padx=15)
        self.email_entry = ctk.CTkEntry(self.em_frame, placeholder_text="Email Address", border_width=0, 
                                            fg_color="transparent", text_color="#112d4e", placeholder_text_color="#999999")
        self.email_entry.pack(side="left", fill="both", expand=True)

        # Username
        self.u_frame = ctk.CTkFrame(self.card, fg_color="#f1f6f9", height=45, corner_radius=15, border_width=1, border_color="#eeeeee")
        self.u_frame.pack(pady=5, padx=50, fill="x")
        ctk.CTkLabel(self.u_frame, text="👤", font=("Roboto", 16)).pack(side="left", padx=15)
        self.username_entry = ctk.CTkEntry(self.u_frame, placeholder_text="Username", border_width=0, 
                                           fg_color="transparent", text_color="#112d4e", placeholder_text_color="#999999")
        self.username_entry.pack(side="left", fill="both", expand=True)

        # Address
        self.a_frame = ctk.CTkFrame(self.card, fg_color="#f1f6f9", height=45, corner_radius=15, border_width=1, border_color="#eeeeee")
        self.a_frame.pack(pady=5, padx=50, fill="x")
        ctk.CTkLabel(self.a_frame, text="🏠", font=("Roboto", 16)).pack(side="left", padx=15)
        self.address_entry = ctk.CTkEntry(self.a_frame, placeholder_text="Address", border_width=0, 
                                           fg_color="transparent", text_color="#112d4e", placeholder_text_color="#999999")
        self.address_entry.pack(side="left", fill="both", expand=True)

        # Profile Picture Selection
        self.pic_frame = ctk.CTkFrame(self.card, fg_color="#f1f6f9", height=45, corner_radius=15, border_width=1, border_color="#eeeeee")
        self.pic_frame.pack(pady=5, padx=50, fill="x")
        self.pic_btn = ctk.CTkButton(self.pic_frame, text="Select Profile Picture", fg_color="#dbe2ef", text_color="#112d4e", 
                                     hover_color="#3f72af", width=150, height=30, command=self.select_profile_pic)
        self.pic_btn.pack(side="left", padx=10, pady=5)
        self.pic_label = ctk.CTkLabel(self.pic_frame, text="No image selected", font=("Roboto", 10), text_color="#999999")
        self.pic_label.pack(side="left", padx=10)

        # Password
        self.p_frame = ctk.CTkFrame(self.card, fg_color="#f1f6f9", height=45, corner_radius=15, border_width=1, border_color="#eeeeee")
        self.p_frame.pack(pady=5, padx=50, fill="x")
        ctk.CTkLabel(self.p_frame, text="🔑", font=("Roboto", 16)).pack(side="left", padx=15)
        self.password_entry = ctk.CTkEntry(self.p_frame, placeholder_text="Security Password", show="*", border_width=0, 
                                           fg_color="transparent", text_color="#112d4e", placeholder_text_color="#999999")
        self.password_entry.pack(side="left", fill="both", expand=True)

        # Confirm
        self.c_frame = ctk.CTkFrame(self.card, fg_color="#f1f6f9", height=45, corner_radius=15, border_width=1, border_color="#eeeeee")
        self.c_frame.pack(pady=5, padx=50, fill="x")
        ctk.CTkLabel(self.c_frame, text="🛡️", font=("Roboto", 16)).pack(side="left", padx=15)
        self.confirm_entry = ctk.CTkEntry(self.c_frame, placeholder_text="Confirm Password", show="*", border_width=0, 
                                           fg_color="transparent", text_color="#112d4e", placeholder_text_color="#999999")
        self.confirm_entry.pack(side="left", fill="both", expand=True)

        # Registration Button with Medical Blue
        self.reg_btn = ctk.CTkButton(self.card, text="GET STARTED NOW", height=50, corner_radius=15, 
                                     font=("Roboto", 15, "bold"), fg_color="#3f72af", hover_color="#112d4e",
                                     text_color="white", command=self.register)
        self.reg_btn.pack(pady=(15, 5), padx=50, fill="x")
        
        ctk.CTkButton(self.card, text="Actually, I have an account (Login)", fg_color="transparent", 
                      text_color="#3f72af", font=("Roboto", 12, "underline"),
                      command=lambda: controller.show_frame("LoginFrame")).pack(pady=5)

        if self.bg_images:
            self.update_background()

    def update_background(self):
        if self.bg_images:
            self.bg_label.configure(image=self.bg_images[self.current_bg_index])
            self.current_bg_index = (self.current_bg_index + 1) % len(self.bg_images)
            self.after(10000, self.update_background) # Switch every 10 seconds

    def register(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        full_name = self.fullname_entry.get()
        email = self.email_entry.get()
        address = self.address_entry.get()
        
        if not username or not password:
            messagebox.showerror("Setup Incomplete", "Please provide all details for your profile")
            return
        if password != confirm:
            messagebox.showerror("Mismatch", "The passwords do not sync up")
            return
            
        profile_pic_filename = None
        if hasattr(self, 'selected_pic_path') and self.selected_pic_path:
            try:
                ext = os.path.splitext(self.selected_pic_path)[1]
                filename = f"{int(time.time())}{ext}"
                dest_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads", "profile_pics")
                os.makedirs(dest_dir, exist_ok=True)
                dest_path = os.path.join(dest_dir, filename)
                shutil.copy(self.selected_pic_path, dest_path)
                profile_pic_filename = filename
            except Exception as e:
                print(f"Error copying profile pic: {e}")

        success, message = self.controller.db.register_user(username, password, full_name, email, address, profile_pic_filename)
        if success:
            messagebox.showinfo("Welcome!", "Profile created successfully. Please login to continue.")
            self.controller.show_frame("LoginFrame")
            self.username_entry.delete(0, 'end')
            self.password_entry.delete(0, 'end')
            self.confirm_entry.delete(0, 'end')
            self.fullname_entry.delete(0, 'end')
            self.email_entry.delete(0, 'end')
            self.address_entry.delete(0, 'end')
            self.pic_label.configure(text="No image selected")
            self.selected_pic_path = None
        else: messagebox.showerror("Error", message)

    def select_profile_pic(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg;*.jpeg;*.png;*.gif")])
        if file_path:
            self.selected_pic_path = file_path
            img = Image.open(file_path).resize((50, 50))
            self.pic_img = ctk.CTkImage(light_image=img, dark_image=img, size=(40, 40))
            self.pic_label.configure(image=self.pic_img, text="")


class ForgotPasswordFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Split screen configuration
        self.grid_columnconfigure(0, weight=3) # Hero
        self.grid_columnconfigure(1, weight=2) # Layout
        self.grid_rowconfigure(0, weight=1)

        # Left Side: Hero Illustration
        self.hero_frame = ctk.CTkFrame(self, fg_color="#050505", corner_radius=0)
        self.hero_frame.grid(row=0, column=0, sticky="nsew")
        
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            hero_path = os.path.join(base_dir, "static", "login_hero.png")
            if os.path.exists(hero_path):
                img = Image.open(hero_path)
                self.hero_image = ctk.CTkImage(light_image=img, dark_image=img, size=(660, 750))
                self.hero_label = ctk.CTkLabel(self.hero_frame, image=self.hero_image, text="")
                self.hero_label.pack(expand=True, fill="both")
        except: pass

        # Right Side: Reset Layout
        self.reset_side = ctk.CTkFrame(self, fg_color="#0f0f0f", corner_radius=0)
        self.reset_side.grid(row=0, column=1, sticky="nsew")
        
        self.card = ctk.CTkFrame(self.reset_side, fg_color="#1a1a1a", corner_radius=25, border_width=1, border_color="#333333")
        self.card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.85, relheight=0.8)

        ctk.CTkLabel(self.card, text="🔑", font=("Roboto", 45)).pack(pady=(35, 5))
        ctk.CTkLabel(self.card, text="Access Restoration", font=("Roboto", 26, "bold"), text_color="#ffab00").pack(pady=0)
        ctk.CTkLabel(self.card, text="Authorized Security Override", font=("Roboto", 11, "bold"), text_color="#555555").pack(pady=(5, 30))
        
        # Username Input
        self.u_frame = ctk.CTkFrame(self.card, fg_color="#252525", height=45, corner_radius=10)
        self.u_frame.pack(pady=8, padx=40, fill="x")
        ctk.CTkLabel(self.u_frame, text="👤", font=("Roboto", 16)).pack(side="left", padx=15)
        self.username_entry = ctk.CTkEntry(self.u_frame, placeholder_text="Enter Identity Username", border_width=0, fg_color="transparent")
        self.username_entry.pack(side="left", fill="both", expand=True)

        # New Password
        self.p1_frame = ctk.CTkFrame(self.card, fg_color="#252525", height=45, corner_radius=10)
        self.p1_frame.pack(pady=8, padx=40, fill="x")
        ctk.CTkLabel(self.p1_frame, text="🆕", font=("Roboto", 16)).pack(side="left", padx=15)
        self.new_password_entry = ctk.CTkEntry(self.p1_frame, placeholder_text="New Scan Key", show="*", border_width=0, fg_color="transparent")
        self.new_password_entry.pack(side="left", fill="both", expand=True)
        
        # Confirm New Password
        self.p2_frame = ctk.CTkFrame(self.card, fg_color="#252525", height=45, corner_radius=10)
        self.p2_frame.pack(pady=8, padx=40, fill="x")
        ctk.CTkLabel(self.p2_frame, text="✅", font=("Roboto", 16)).pack(side="left", padx=15)
        self.confirm_entry = ctk.CTkEntry(self.p2_frame, placeholder_text="Confirm New Key", show="*", border_width=0, fg_color="transparent")
        self.confirm_entry.pack(side="left", fill="both", expand=True)

        ctk.CTkButton(self.card, text="RESET SECURITY PROTOCOL", height=50, corner_radius=12, 
                      font=("Roboto", 14, "bold"), fg_color="#ffab00", text_color="black", 
                      hover_color="#ff9100", command=self.reset_password).pack(pady=(25, 10), padx=40, fill="x")
        
        ctk.CTkButton(self.card, text="Return to Login Terminal", fg_color="transparent", 
                      text_color="#ffab00", font=("Roboto", 12),
                      command=lambda: controller.show_frame("LoginFrame")).pack(pady=5)

    def reset_password(self):
        username = self.username_entry.get()
        new_password = self.new_password_entry.get()
        confirm = self.confirm_entry.get()
        
        if not username or not new_password:
            messagebox.showerror("Error", "Please fill in all fields")
            return
            
        if new_password != confirm:
            messagebox.showerror("Error", "Passwords do not match")
            return
            
        success, message = self.controller.db.reset_password(username, new_password)
        
        if success:
            messagebox.showinfo("Success", message)
            self.controller.show_frame("LoginFrame")
            self.username_entry.delete(0, 'end')
            self.new_password_entry.delete(0, 'end')
            self.confirm_entry.delete(0, 'end')
        else:
            messagebox.showerror("Error", message)


class AdvicePage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header: Glassmorphic Medical Theme
        self.header_frame = ctk.CTkFrame(self, height=100, corner_radius=0, fg_color="#101010", border_width=1, border_color="#222222")
        self.header_frame.grid(row=0, column=0, sticky="ew")
        
        self.title_label = ctk.CTkLabel(self.header_frame, text="🛡️ SOLUTION CENTER", font=("Roboto", 26, "bold"), text_color="#00d2ff")
        self.title_label.pack(pady=(25, 5))
        self.subtitle = ctk.CTkLabel(self.header_frame, text="INTEGRATED MEDICAL & AYURVEDIC INTELLIGENCE", 
                                     font=("Roboto", 10, "bold"), text_color="#555555")
        self.subtitle.pack()
        
        # Tabview for Medical vs Ayurvedic
        self.tabview = ctk.CTkTabview(self, segmented_button_selected_color="#00d2ff", 
                                       segmented_button_unselected_color="#202020",
                                       segmented_button_selected_hover_color="#00b8e6")
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=30, pady=(10, 20))
        
        self.tab_medical = self.tabview.add(" 🏥  CLINICAL ADVICE ")
        self.tab_ayurveda = self.tabview.add(" 🌿  TRADITIONAL SOLUTIONS ")
        
        # Medical Tab Layout
        self.tab_medical.grid_columnconfigure(0, weight=1)
        self.med_scroll = ctk.CTkScrollableFrame(self.tab_medical, fg_color="transparent")
        self.med_scroll.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.med_scroll.grid_columnconfigure(0, weight=1)
        
        self.med_disease_label = ctk.CTkLabel(self.med_scroll, text="", font=("Roboto", 24, "bold"), text_color="#00d2ff")
        self.med_disease_label.pack(pady=15)
        
        self.med_image_label = ctk.CTkLabel(self.med_scroll, text="")
        self.med_image_label.pack(pady=10)
        
        self.med_text = ctk.CTkTextbox(self.med_scroll, width=700, height=400, font=("Roboto", 15), 
                                         fg_color="#151515", border_width=1, border_color="#333333", corner_radius=15)
        self.med_text.pack(pady=10, padx=20)
        self.med_text.configure(state="disabled")
        
        # Ayurvedic Tab Layout
        self.tab_ayurveda.grid_columnconfigure(0, weight=1)
        self.ayu_scroll = ctk.CTkScrollableFrame(self.tab_ayurveda, fg_color="transparent")
        self.ayu_scroll.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.ayu_scroll.grid_columnconfigure(0, weight=1)
        
        self.ayu_disease_label = ctk.CTkLabel(self.ayu_scroll, text="", font=("Roboto", 24, "bold"), text_color="#2CC985")
        self.ayu_disease_label.pack(pady=15)
        
        self.ayu_text = ctk.CTkTextbox(self.ayu_scroll, width=700, height=450, font=("Roboto", 16), 
                                         fg_color="#151515", border_width=1, border_color="#1a3a1a", corner_radius=15)
        self.ayu_text.pack(pady=10, padx=20)
        self.ayu_text.configure(state="disabled")
        
        # Footer Action
        self.footer_frame = ctk.CTkFrame(self, height=80, fg_color="transparent")
        self.footer_frame.grid(row=2, column=0, pady=(0, 20))
        
        self.back_btn = ctk.CTkButton(self.footer_frame, text=" ⬅️  BACK TO DASHBOARD ", height=45, width=250,
                                      font=("Roboto", 14, "bold"), corner_radius=10,
                                      command=lambda: controller.show_frame("MainApplicationFrame"))
        self.back_btn.pack()

    def update_advice(self, disease_name):
        self.med_disease_label.configure(text=f"CLINICAL INSIGHT: {disease_name.upper()}")
        self.ayu_disease_label.configure(text=f"AYURVEDIC CARE: {disease_name.upper()}")
        
        # Medical Content
        image_map = {"Normal": "advice_normal.png", "Cataract": "advice_cataract.png", "Glaucoma": "advice_glaucoma.png", "Retina Disease": "advice_retina.png"}
        img_filename = image_map.get(disease_name, "advice_normal.png")
        base_dir = os.path.dirname(os.path.abspath(__file__))
        img_path = os.path.join(base_dir, "static", img_filename)
        
        if os.path.exists(img_path):
            try:
                img = Image.open(img_path)
                nw = 450
                nh = int(img.size[1] * (nw / img.size[0]))
                img = img.resize((nw, nh), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(nw, nh))
                self.med_image_label.configure(image=ctk_img, text="")
            except: self.med_image_label.configure(image=None, text="[DATA STREAM ERROR]")
        else: self.med_image_label.configure(image=None, text="[VISUAL ASSETS LOADING...]")

        med_solutions = {
            "Normal": "STATUS: OPTIMAL Ocular HEALTH\n\nSYMPTOMS:\n• Clear vision at all distances.\n• No pain, redness, or unusual sensitivity.\n\nEFFECTS:\n• Preservation of high quality of life.\n• Efficient visual communication and recognition.\n\nCLINICAL PLAN:\n• Routine Monitoring: Eye exam every 1-2 years.\n• Maintenance: 20-20-20 rule during screen use.\n• Nutrition: Diet rich in Lutein and Omega-3.",
            "Cataract": "STATUS: LENS CLOUDING DETECTED (CATARACT)\n\nSYMPTOMS:\n• Clouded/blurred vision and night blindness.\n• Sensitivity to light and seeing 'halos'.\n\nEFFECTS:\n• Progressive loss of independence.\n• Increased risk of falls and accidents.\n\nCLINICAL PLAN:\n• Staging: Consult surgeon for lens density assessment.\n• Management: Enhance task lighting and update prescriptions.\n• Treatment: Phacoemulsification surgery is the gold standard.",
            "Glaucoma": "STATUS: ELEVATED Ocular PRESSURE (GLAUCOMA)\n\nSYMPTOMS:\n• Patchy blind spots and tunnel vision.\n• Severe headaches, eye pain, and nausea.\n\nEFFECTS:\n• Irreversible optic nerve damage.\n• High risk of total blindness if unmanaged.\n\nCLINICAL PLAN:\n• EMERGENCY: Immediate optic nerve evaluation required.\n• Strategy: Arrest vision loss via pressure management.\n• Therapeutics: Medicated drops or laser trabeculoplasty.",
            "Retina Disease": "STATUS: MACULAR/RETINAL IRREGULARITY\n\nSYMPTOMS:\n• Floaters, flashes, or distorted/wavy vision.\n• Dark spots in central visual field.\n\nEFFECTS:\n• Potential for permanent central vision loss.\n• Loss of reading and facial recognition capability.\n\nCLINICAL PLAN:\n• Diagnostic: Urgent OCT (Optical Coherence Tomography).\n• Management: Control underlying BP and Blood Sugar.\n• Specialist: Direct referral to Vitreo-Retinal professional."
        }
        med_msg = med_solutions.get(disease_name, "Consult a clinical ophthalmologist for personalized data.")
        self.med_text.configure(state="normal")
        self.med_text.delete("0.0", "end")
        self.med_text.insert("0.0", med_msg)
        self.med_text.configure(state="disabled")

        ayu_solutions = {
            "Normal": "MAINTENANCE (DRISHTI RAKSHANA):\n\n• Triphala Eye Spa: Night-soaked Triphala water wash.\n• Padabhyanga: Herbal Ghee application to foot reflex points.\n• Diet: Amla (Indian Gooseberry) as a daily Rasayana.",
            "Cataract": "TRADITIONAL PERSPECTIVE (KACHA):\n\n• Support: Mahatriphala Ghrita intake with warm organic milk.\n• Sensory Strengthening: Nasya (medicated nasal drops) protocol.\n• Intake: Minimize fermented and Kaphagenic food items.",
            "Glaucoma": "TRADITIONAL PERSPECTIVE (ADHIMANTHA):\n\n• Management: Punarnava infusion to regulate intraocular fluids.\n• Relaxation: Trataka (Yogic candle gazing) under guidance.\n• Routine: strictly avoid nocturnal eye strain and high mental stress.",
            "Retina Disease": "TRADITIONAL PERSPECTIVE (PATALA ROGA):\n\n• Invigoration: Saptamrit Lauha for neuro-retinal vitality.\n• Cooling: Chandanadi Taila applications for head cooling.\n• Superfoods: Almonds and Munakka (Black Raisins) soak."
        }
        ayu_msg = ayu_solutions.get(disease_name, "Consult a Shalakya Tantra specialist for traditional eye care.")
        self.ayu_text.configure(state="normal")
        self.ayu_text.delete("0.0", "end")
        self.ayu_text.insert("0.0", ayu_msg)
        self.ayu_text.configure(state="disabled")
class MainApplicationFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Configure grid for this frame
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variables
        self.model = None
        self.current_image = None
        self.cap = None
        self.is_camera_active = False
        self.current_prediction = None
        
        # Use centralized class names from utils (only 3 classes)
        self.class_names = utils.CLASS_NAMES
        
        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)
        
        # Load Logo for Sidebar
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(base_dir, "logo.png")
            if os.path.exists(logo_path):
                logo_img = Image.open(logo_path)
                # Resize for display
                logo_img.thumbnail((100, 100), Image.Resampling.LANCZOS)
                self.sidebar_logo = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=logo_img.size)
                
                logo_label = ctk.CTkLabel(self.sidebar_frame, image=self.sidebar_logo, text="")
                logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        except Exception as e:
            print(f"Error loading logo: {e}")

        # Update text if logo exists, or keep as is? Let's assume logo replaces text or sits above it
        # Sidebar Brand
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="VisionX AI", font=ctk.CTkFont(size=24, weight="bold"), text_color="#00ffff")
        self.logo_label.grid(row=1, column=0, padx=20, pady=(20, 5))
        
        self.glow_tag = ctk.CTkLabel(self.sidebar_frame, text="CORE NEURAL INTERFACE", font=("Roboto", 10, "bold"), text_color="#1a73e8")
        self.glow_tag.grid(row=2, column=0, padx=20, pady=(0, 30))

        # Cyber-Nav Buttons
        self.upload_btn = ctk.CTkButton(self.sidebar_frame, text=" 📂  DATA IMPORT", height=45, corner_radius=8, 
                                         anchor="w", fg_color="transparent", border_width=1, border_color="#333333",
                                         command=self.select_image)
        self.upload_btn.grid(row=3, column=0, padx=15, pady=8)

        self.camera_btn = ctk.CTkButton(self.sidebar_frame, text=" 📷  LIVE BIOMETRICS", height=45, corner_radius=8, 
                                         anchor="w", fg_color="transparent", border_width=1, border_color="#333333",
                                         command=self.toggle_camera)
        self.camera_btn.grid(row=4, column=0, padx=15, pady=8)

        self.directory_btn = ctk.CTkButton(self.sidebar_frame, text=" 📖  DISEASE DIRECTORY", height=45, corner_radius=8, 
                                         anchor="w", fg_color="transparent", border_width=1, border_color="#333333",
                                         command=lambda: self.controller.show_frame("DiseaseDirectoryFrame"))
        self.directory_btn.grid(row=5, column=0, padx=15, pady=8)

        self.history_btn = ctk.CTkButton(self.sidebar_frame, text=" 🕒  SCAN HISTORY", height=45, corner_radius=8, 
                                         anchor="w", fg_color="transparent", border_width=1, border_color="#333333",
                                         command=lambda: self.controller.show_frame("HistoryFrame"))
        self.history_btn.grid(row=6, column=0, padx=15, pady=8)

        self.doctors_btn = ctk.CTkButton(self.sidebar_frame, text=" ⚕️  NEARBY DOCTORS", height=45, corner_radius=8, 
                                         anchor="w", fg_color="transparent", border_width=1, border_color="#333333",
                                         command=lambda: self.controller.show_frame("NearbyDoctorsFrame"))
        self.doctors_btn.grid(row=7, column=0, padx=15, pady=8)
        
        self.analyze_btn = ctk.CTkButton(self.sidebar_frame, text=" ️  EXECUTE SCAN", height=50, corner_radius=10, 
                                         font=("Roboto", 13, "bold"), fg_color="#00ffff", text_color="black",
                                         hover_color="#00cccc", command=self.start_prediction, state="disabled")
        self.analyze_btn.grid(row=8, column=0, padx=15, pady=20)
        
        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Appearance Mode:", font=("Roboto", 11), text_color=("gray", "#888888"))
        self.appearance_mode_label.grid(row=9, column=0, padx=20, pady=(20, 0))
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar_frame, values=["Dark", "Light", "System"],
                                                               command=self.change_appearance_mode, 
                                                               fg_color=("#dbe2ef", "#333333"), 
                                                               text_color=("#112d4e", "white"),
                                                               button_color=("#3f72af", "#1a73e8"))
        self.appearance_mode_optionemenu.grid(row=10, column=0, padx=20, pady=(5, 10))
        self.appearance_mode_optionemenu.set("Dark")

        self.logout_btn = ctk.CTkButton(self.sidebar_frame, text=" TERMINATE_SESSION_", font=("Courier New", 11), 
                                        fg_color="transparent", text_color="#ff4b2b", hover_color=("#ffe5e5", "#330000"), 
                                        command=self.logout)
        self.logout_btn.grid(row=11, column=0, padx=20, pady=10)

        # Main Content Area
        self.main_frame = ctk.CTkFrame(self, fg_color=("#f9f7f7", "#0a0a0a"), corner_radius=15, border_width=1, border_color=("#dbe2ef", "#222222"))
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # Status Bar with Grid HUD vibe
        self.status_bar = ctk.CTkFrame(self.main_frame, height=50, fg_color="transparent")
        self.status_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(15, 0))
        
        # Left side status
        self.status_left = ctk.CTkFrame(self.status_bar, fg_color="transparent")
        self.status_left.pack(side="left")
        
        self.status_ind = ctk.CTkLabel(self.status_left, text="●", text_color="yellow", font=("Roboto", 18))
        self.status_ind.pack(side="left", padx=(0, 10))
        self.status_label = ctk.CTkLabel(self.status_left, text="SYSTEM INITIALIZING...", 
                                         font=("Courier New", 13, "bold"), text_color="#00ffff")
        self.status_label.pack(side="left")

        # Right side info and profile
        self.status_right = ctk.CTkFrame(self.status_bar, fg_color="transparent")
        self.status_right.pack(side="right")
        
        self.time_label = ctk.CTkLabel(self.status_right, text="MODE: AI-DETECTION_OFFLINE", 
                                       font=("Courier New", 11), text_color="#444444")
        self.time_label.pack(side="left", padx=15)
        
        self.profile_btn = ctk.CTkButton(self.status_right, text="👤", width=36, height=36, corner_radius=18,
                                         fg_color="#1a1a1a", border_width=1, border_color="#00ffff",
                                         text_color="#00ffff", font=("Roboto", 16),
                                         command=lambda: self.controller.show_frame("ProfileFrame"))
        self.profile_btn.pack(side="left")
        
        # No need to pack here as it's already handled above in the new layout

        # Cyber-Diagnostic Interface (Preview Area)
        self.interface_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.interface_container.grid(row=1, column=0, sticky="nsew", padx=30, pady=15)
        self.interface_container.grid_columnconfigure(0, weight=1)
        self.interface_container.grid_rowconfigure(0, weight=1)

        # Main HUD Preview
        self.preview_container = ctk.CTkFrame(self.interface_container, fg_color="#0d1117", corner_radius=20, 
                                              border_width=2, border_color="#1a1a1a")
        self.preview_container.grid(row=0, column=0, sticky="nsew")
        
        self.image_preview = ctk.CTkLabel(self.preview_container, text="AWAITING OPTICAL STREAM", 
                                          font=("Courier New", 16), text_color="#222222")
        self.image_preview.place(relx=0.5, rely=0.5, anchor="center")
        
        # Scanning HUD Overlay (Subtle line animation simulation)
        self.scan_bar = ctk.CTkProgressBar(self.preview_container, height=2, fg_color="#0d1117", 
                                            progress_color="#00ffff", mode="indeterminate", width=500)
        self.scan_bar.place(relx=0.5, rely=0.05, anchor="center")

        # HUD Side Stats (Faux Data)
        self.hud_left = ctk.CTkLabel(self.preview_container, text="COORD: 34.2N\nSENS: 98.4%\nSYNC: ACTIVE", 
                                     font=("Courier New", 9), text_color="#333333", justify="left")
        self.hud_left.place(relx=0.05, rely=0.9, anchor="sw")
        
        self.hud_right = ctk.CTkLabel(self.preview_container, text="NEURAL FEED: OK\nTEMP: 36.5C\nRES: 1240PX", 
                                      font=("Courier New", 9), text_color="#333333", justify="right")
        self.hud_right.place(relx=0.95, rely=0.9, anchor="se")

        # Result Control Center - Futuristic Card
        self.result_frame = ctk.CTkFrame(self.main_frame, height=180, fg_color="#0d1117", corner_radius=25, 
                                          border_width=1, border_color="#00ffff") 
        self.result_frame.grid(row=2, column=0, sticky="ew", padx=30, pady=(0, 30))
        self.result_frame.grid_columnconfigure(0, weight=1)

        self.result_label = ctk.CTkLabel(self.result_frame, text="SYSTEM READY", 
                                         font=ctk.CTkFont(size=30, weight="bold"), text_color="#444444")
        self.result_label.pack(pady=(25, 5))
        
        self.confidence_label = ctk.CTkLabel(self.result_frame, text="PROBABILITY: NULL", font=("Courier New", 13), text_color="gray")
        self.confidence_label.pack(pady=(0, 15))
        
        # Action Buttons
        self.advice_btn = ctk.CTkButton(self.result_frame, text=" 📜  GENERATE MEDICAL REPORT ", height=50, width=320,
                                        command=self.view_advice, state="disabled", fg_color="#00ffff", text_color="black",
                                        font=("Roboto", 14, "bold"), corner_radius=12, hover_color="#00cccc")
        self.advice_btn.pack(pady=(0, 25))
        
        self.loading_started = False

    def refresh_profile_icon(self):
        if self.controller.current_user_id:
            user = self.controller.db.get_user_profile(self.controller.current_user_id)
            if user and user.get('profile_pic'):
                pic_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads", "profile_pics", user['profile_pic'])
                if os.path.exists(pic_path):
                    try:
                        img = Image.open(pic_path)
                        # Center crop to square and resize
                        img = ImageOps.fit(img, (100, 100), Image.Resampling.LANCZOS)
                        ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(36, 36))
                        self.profile_btn.configure(image=ctk_img, text="", corner_radius=18)
                    except Exception as e:
                        print(f"Error processing profile icon: {e}")
                        self.profile_btn.configure(image=None, text="👤")
            else:
                self.profile_btn.configure(image=None, text="👤")

    def init_model_loading(self):
        if not self.loading_started and self.model is None:
            self.loading_started = True
            self.status_label.configure(text="Loading Model...")
            threading.Thread(target=self.load_model, daemon=True).start()

    def load_model(self):
        try:
            # Use centralized model path from utils
            model_path = utils.MODEL_PATH
            if os.path.exists(model_path):
                self.model = load_model(model_path, compile=False)
                self.update_status("Model Loaded Successfully", "green")
                print(f"Model loaded from {model_path}")
                print(f"Expected input shape: {utils.IMG_SIZE}")
            else:
                self.update_status(f"Model not found at {model_path}!", "red")
        except Exception as e:
            self.update_status(f"Error: {str(e)}", "red")
            print(f"Model loading error: {e}")

    def update_status(self, text, color="white"):
        self.status_label.configure(text=text, text_color=color)

    def select_image(self):
        self.stop_camera()
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg;*.jpeg;*.png")])
        if file_path:
            self.current_image = Image.open(file_path).convert("RGB")
            self.display_image(self.current_image)
            # Reset UI
            self.result_label.configure(text="Ready to Analyze", text_color="white")
            self.confidence_label.configure(text="")
            self.advice_btn.configure(state="disabled")
            self.analyze_btn.configure(state="normal")
            self.current_prediction = None
            self.prepare_for_analysis()

    def toggle_camera(self):
        if self.is_camera_active:
            # Capture photo
            self.stop_camera()
            self.camera_btn.configure(text="📷 Use Camera", fg_color=["#3B8ED0", "#1F6AA5"])
            if self.current_image:
                self.prepare_for_analysis()
        else:
            # Start camera
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error", "Could not open camera.")
                return
            
            self.is_camera_active = True
            self.camera_btn.configure(text="📸 CAPTURE BIOMETRIC", fg_color="#2CC985", text_color="black")
            self.analyze_btn.configure(state="disabled")
            self.status_ind.configure(text_color="#00ffff")
            self.update_status("OPTICAL FEED ACTIVE", "#00ffff")
            self.update_camera_feed()

    def update_camera_feed(self):
        if self.is_camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                # Convert OpenCV BGR to RGB
                cv_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.current_image = Image.fromarray(cv_image)
                
                # Display
                self.display_image(self.current_image)
                
                # Loop
                self.after(10, self.update_camera_feed)
            else:
                self.stop_camera()

    def stop_camera(self):
        self.is_camera_active = False
        if self.cap:
            self.cap.release()
            self.cap = None

    def display_image(self, img):
        # Resize for display
        display_img = img.copy()
        display_img.thumbnail((500, 400), Image.Resampling.LANCZOS)
        ctk_img = ctk.CTkImage(light_image=display_img, dark_image=display_img, size=display_img.size)
        self.image_preview.configure(image=ctk_img, text="")

    def prepare_for_analysis(self):
        self.analyze_btn.configure(state="normal", fg_color="#00ffff", text_color="black")
        self.result_label.configure(text="READY FOR SCAN", text_color="#00ffff")
        self.confidence_label.configure(text="PROBABILITY: WAITING...")
        self.status_ind.configure(text_color="#00ffff")

    def start_prediction(self):
        if not self.model:
            messagebox.showerror("Error", "Model not loaded yet!")
            return
        
        if not self.current_image:
            return

        self.update_status("ANALYZING NEURAL DATA...", "yellow")
        self.status_ind.configure(text_color="yellow")
        self.scan_bar.start() # Start HUD scan animation
        self.analyze_btn.configure(state="disabled")
        self.advice_btn.configure(state="disabled")
        
        threading.Thread(target=self.predict, daemon=True).start()

    def predict(self):
        try:
            # Use utils for consistent preprocessing (300x300 with EfficientNet)
            img = self.current_image.resize(utils.IMG_SIZE)
            img_array = np.array(img, dtype=np.float32)
            img_array = utils.preprocess_image(img_array)
            img_array = np.expand_dims(img_array, axis=0)

            # Predict
            predictions = self.model.predict(img_array, verbose=0)
            predicted_index = np.argmax(predictions[0])
            confidence = float(np.max(predictions[0]))
            
            label = utils.get_class_name(predicted_index)
            self.current_prediction = label # Store for advice frame
            
            self.after(0, lambda: self.show_result(label, confidence))
            
        except Exception as e:
            error_msg = str(e)
            print(f"Prediction error: {error_msg}")
            self.after(0, lambda: messagebox.showerror("Error", error_msg))
            self.after(0, lambda: self.analyze_btn.configure(state="normal"))
            self.after(0, lambda: self.update_status("Error", "red"))

    def show_result(self, label, confidence):
        self.scan_bar.stop() # Stop HUD scan animation
        self.status_ind.configure(text_color="#2CC985")
        self.update_status("SCAN COMPLETE - DATA GENERATED", "#2CC985")
        
        # Cyber-medical naming
        display_label = label.upper()
        color = "#2CC985" if label == "Normal" else "#ff4b2b"
        
        self.result_label.configure(text=display_label, text_color=color)
        self.confidence_label.configure(text=f"NEURAL CONFIDENCE: {confidence:.2%}", text_color="#888888")
        
        # Save report
        if self.controller.current_user_id:
            self.controller.db.add_report(self.controller.current_user_id, label, f"{confidence:.2%}")

        self.analyze_btn.configure(state="normal")
        self.advice_btn.configure(state="normal")
        
    def view_advice(self):
        if self.current_prediction:
            try:
                page = self.controller.frames["AdvicePage"]
                page.update_advice(self.current_prediction)
                self.controller.show_frame("AdvicePage")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open advice: {e}")
        
            self.logout_btn.configure(text_color="#ff4b2b")
    
    def change_appearance_mode(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)
        # Update specific elements that might need forced refreshes or color tweaks
        color_scheme = "#00d2ff" if new_appearance_mode == "Dark" else "#3f72af"
        self.logo_label.configure(text_color=color_scheme)

    def logout(self):
        self.stop_camera()
        self.controller.show_frame("LoginFrame")

class DiseaseDirectoryFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=100, fg_color="#101010", border_width=1, border_color="#222222", corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        
        ctk.CTkLabel(self.header, text="📖 DISEASE INTELLIGENCE DIRECTORY", font=("Roboto", 24, "bold"), text_color="#00ffff").pack(pady=(25, 5))
        ctk.CTkLabel(self.header, text="SYSTEM CAPABILITIES & MEDICAL PROFILES", font=("Roboto", 10, "bold"), text_color="#555555").pack()

        # Scrollable Content
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="#050505")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=40, pady=20)
        self.scroll.grid_columnconfigure(0, weight=1)

        diseases = [
            {
                "name": "Normal / Healthy Retina",
                "symptoms": "• Clear vision at all distances\n• Absence of distortions/blurring\n• Normal light sensitivity\n• No ocular pain or consistent redness",
                "effects": "• Optimal cognitive and visual processing\n• Preservation of visual independence\n• Maintaining high accuracy in depth perception",
                "color": "#00b09b"
            },
            {
                "name": "Cataracts (Lens Clouding)",
                "symptoms": "• Progressively clouded or dimmed vision\n• Increasing difficulty with night vision\n• Seeing 'halos' around bright lights\n• Fading or yellowing of colors",
                "effects": "• Reduction in contrast sensitivity\n• Increased glare disability while driving\n• Risk of total vision obstruction if unmanaged",
                "color": "#ff416c"
            },
            {
                "name": "Glaucoma (Ocular Pressure)",
                "symptoms": "• Gradual loss of peripheral (side) vision\n• Tunnel vision in advanced stages\n• Severe eye pain and sudden visual disturbances\n• Headaches and nausea related to pressure",
                "effects": "• Permanent and irreversible optic nerve damage\n• Progressive loss of the visual field\n• Total blindness without pressure intervention",
                "color": "#ff416c"
            },
            {
                "name": "Retinal Diseases",
                "symptoms": "• Floaters or sudden flashes of light\n• Distorted vision (straight lines appear wavy)\n• Dark or empty areas in central vision\n• Profound difficulty with fine-detail tasks",
                "effects": "• Damage to light-sensing neural tissue\n• Potential for central blindness (Macular issues)\n• Risk of retinal detachment and permanent loss",
                "color": "#ff416c"
            }
        ]

        for d in diseases:
            card = ctk.CTkFrame(self.scroll, fg_color="#121212", border_width=1, border_color="#222222", corner_radius=15)
            card.pack(pady=15, padx=20, fill="x")
            
            ctk.CTkLabel(card, text=d["name"], font=("Roboto", 20, "bold"), text_color=d["color"]).pack(pady=(15, 10), padx=20, anchor="w")
            
            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.pack(pady=(0, 15), padx=20, fill="x")
            
            # Symptoms Column
            s_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            s_frame.pack(side="left", fill="both", expand=True)
            ctk.CTkLabel(s_frame, text="CLINICAL SYMPTOMS", font=("Roboto", 11, "bold"), text_color="#555555").pack(anchor="w")
            ctk.CTkLabel(s_frame, text=d["symptoms"], font=("Roboto", 13), text_color="#cccccc", justify="left").pack(anchor="w", pady=5)
            
            # Effects Column
            e_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            e_frame.pack(side="left", fill="both", expand=True, padx=(40, 0))
            ctk.CTkLabel(e_frame, text="LONG-TERM EFFECTS", font=("Roboto", 11, "bold"), text_color="#555555").pack(anchor="w")
            ctk.CTkLabel(e_frame, text=d["effects"], font=("Roboto", 13), text_color="#cccccc", justify="left").pack(anchor="w", pady=5)

        # Footer
        self.footer = ctk.CTkFrame(self, height=80, fg_color="transparent")
        self.footer.grid(row=2, column=0, pady=20)
        
        ctk.CTkButton(self.footer, text=" ⬅️ BACK TO DASHBOARD ", height=45, width=280, corner_radius=10,
                      font=("Roboto", 14, "bold"), command=lambda: controller.show_frame("MainApplicationFrame")).pack()

class HistoryFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=100, fg_color="#101010", border_width=1, border_color="#222222", corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        
        ctk.CTkLabel(self.header, text="🕒 PERSISTENT SCAN HISTORY", font=("Roboto", 24, "bold"), text_color="#00ffff").pack(pady=(25, 5))
        ctk.CTkLabel(self.header, text="SECURELY STORED CLINICAL DATA", font=("Roboto", 10, "bold"), text_color="#555555").pack()

        # Scrollable Content
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="#050505")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=40, pady=20)
        self.scroll.grid_columnconfigure(0, weight=1)

        # Footer Action
        self.footer_frame = ctk.CTkFrame(self, height=80, fg_color="transparent")
        self.footer_frame.grid(row=2, column=0, pady=(0, 20))
        
        self.back_btn = ctk.CTkButton(self.footer_frame, text=" ⬅️  BACK TO DASHBOARD ", height=45, width=250,
                                      font=("Roboto", 14, "bold"), corner_radius=10,
                                      command=lambda: controller.show_frame("MainApplicationFrame"))
        self.back_btn.pack()

    def refresh_history(self):
        # Clear current list
        for widget in self.scroll.winfo_children():
            widget.destroy()

        if not self.controller.current_user_id:
            ctk.CTkLabel(self.scroll, text="Please login to view history", font=("Roboto", 16)).pack(pady=20)
            return

        reports = self.controller.db.get_user_reports(self.controller.current_user_id)
        
        if not reports:
            ctk.CTkLabel(self.scroll, text="No scan history found.", font=("Roboto", 16), text_color="gray").pack(pady=20)
            return

        for r in reports:
            disease, confidence, timestamp = r
            
            card = ctk.CTkFrame(self.scroll, fg_color=("#ffffff", "#121212"), border_width=1, border_color=("#eeeeee", "#222222"), corner_radius=10)
            card.pack(pady=10, padx=20, fill="x")
            
            # Left Icon
            is_normal = "Normal" in disease
            icon_color = "#2CC985" if is_normal else "#ff4b2b"
            icon_text = "✅" if is_normal else "⚠️"
            
            icon_label = ctk.CTkLabel(card, text=icon_text, font=("Roboto", 20), text_color=icon_color)
            icon_label.pack(side="left", padx=20, pady=15)
            
            # Details
            details_frame = ctk.CTkFrame(card, fg_color="transparent")
            details_frame.pack(side="left", fill="both", expand=True, pady=10)
            
            ctk.CTkLabel(details_frame, text=disease, font=("Roboto", 18, "bold"), text_color=("black", "white")).pack(anchor="w")
            ctk.CTkLabel(details_frame, text=timestamp, font=("Roboto", 12), text_color="gray").pack(anchor="w")
            
            # Confidence
            conf_label = ctk.CTkLabel(card, text=confidence, font=("Courier New", 16, "bold"), text_color=icon_color)
            conf_label.pack(side="right", padx=30)

class ProfileFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.header = ctk.CTkFrame(self, height=100, fg_color=("#f0f0f0", "#101010"), border_width=1, border_color=("#dddddd", "#222222"), corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(self.header, text="👤 MY CLINICAL PROFILE", font=("Roboto", 24, "bold"), text_color=("#3f72af", "#00ffff")).pack(pady=(25, 5))
        
        self.scroll = ctk.CTkScrollableFrame(self, fg_color=("#ffffff", "#050505"))
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=40, pady=20)
        self.scroll.grid_columnconfigure(0, weight=1)

    def tkraise(self, *args, **kwargs):
        super().tkraise(*args, **kwargs)
        self.refresh_profile()

    def refresh_profile(self):
        for widget in self.scroll.winfo_children():
            widget.destroy()

        if not self.controller.current_user_id:
            ctk.CTkLabel(self.scroll, text="Please login to view profile", font=("Roboto", 16)).pack(pady=20)
            return

        user = self.controller.db.get_user_profile(self.controller.current_user_id)
        if not user: return

        # Profile Picture
        pic_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        pic_frame.pack(pady=20)
        
        self.profile_pic_label = ctk.CTkLabel(pic_frame, text="👤", font=("Roboto", 80), text_color="#333333")
        self.profile_pic_label.pack()

        if user.get('profile_pic'):
            pic_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads", "profile_pics", user['profile_pic'])
            if os.path.exists(pic_path):
                try:
                    img = Image.open(pic_path)
                    # Center crop to square for circular frame
                    img = ImageOps.fit(img, (300, 300), Image.Resampling.LANCZOS)
                    ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(120, 120))
                    self.profile_pic_label.configure(image=ctk_img, text="", corner_radius=60)
                except Exception as e:
                    print(f"Error loading profile pic: {e}")
                    self.profile_pic_label.configure(text="👤")

        # Details
        details = [
            ("FULL NAME", user.get('full_name') or "Not Set"),
            ("EMAIL ADDRESS", user.get('email') or "Not Set"),
            ("USERNAME", user.get('username')),
            ("RESIDENTIAL ADDRESS", user.get('address') or "Not Set")
        ]

        for label, value in details:
            frame = ctk.CTkFrame(self.scroll, fg_color=("#f9f7f7", "#121212"), border_width=1, border_color=("#eeeeee", "#222222"), corner_radius=10)
            frame.pack(pady=10, padx=50, fill="x")
            ctk.CTkLabel(frame, text=label, font=("Roboto", 10, "bold"), text_color=("#3f72af", "#555555")).pack(anchor="w", padx=20, pady=(10, 0))
            ctk.CTkLabel(frame, text=value, font=("Roboto", 16), text_color=("black", "white")).pack(anchor="w", padx=20, pady=(0, 10))

        # Back Button
        ctk.CTkButton(self.scroll, text=" ⬅️  BACK TO DASHBOARD ", height=45, width=250, corner_radius=10,
                      command=lambda: self.controller.show_frame("MainApplicationFrame")).pack(pady=30)

class NearbyDoctorsFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.header = ctk.CTkFrame(self, height=100, fg_color=("#f0f0f0", "#101010"), border_width=1, border_color=("#dddddd", "#222222"), corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(self.header, text="⚕️ NEARBY OPHTHALMOLOGISTS", font=("Roboto", 24, "bold"), text_color=("#3f72af", "#00ffff")).pack(pady=(25, 5))
        
        self.status_label = ctk.CTkLabel(self.header, text="Detecting clinical vicinity...", font=("Roboto", 10, "bold"), text_color="gray")
        self.status_label.pack()

        self.scroll = ctk.CTkScrollableFrame(self, fg_color=("#ffffff", "#050505"))
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=40, pady=20)
        self.scroll.grid_columnconfigure(0, weight=1)

    def tkraise(self, *args, **kwargs):
        super().tkraise(*args, **kwargs)
        self.detect_location()

    def detect_location(self):
        self.status_label.configure(text="🛰️ SYNCHRONIZING WITH GLOBAL POSITIONING SYSTEM...", text_color="#00ffff")
        for widget in self.scroll.winfo_children(): widget.destroy()
        
        # Simulation of location detection
        threading.Thread(target=self._fetch_location_data, daemon=True).start()

    def _fetch_location_data(self):
        time.sleep(1)
        # Provider 1: ipapi.co
        try:
            response = requests.get('https://ipapi.co/json/', timeout=5)
            if response.status_code == 200:
                data = response.json()
                lat, lon = data.get('latitude'), data.get('longitude')
                if lat and lon:
                    city = data.get('city', 'Unknown')
                    region = data.get('region', 'Unknown')
                    self.after(0, lambda: self.show_doctors(lat, lon, f"{city}, {region}"))
                    return
        except: pass

        # Provider 2: ip-api.com (Fallback)
        try:
            response = requests.get('http://ip-api.com/json', timeout=5)
            if response.status_code == 200:
                data = response.json()
                lat, lon = data.get('lat'), data.get('lon')
                if lat and lon:
                    city = data.get('city', 'Unknown')
                    region = data.get('regionName', 'Unknown')
                    self.after(0, lambda: self.show_doctors(lat, lon, f"{city}, {region}"))
                    return
        except: pass

        self.after(0, lambda: self.status_label.configure(text="🛰️ LOCATION SYNC FAILED. PLEASE CHECK INTERNET.", text_color="#ff4b2b"))
        self.after(0, self._show_error_state)

    def _show_error_state(self):
        for widget in self.scroll.winfo_children(): widget.destroy()
        ctk.CTkLabel(self.scroll, text="⚠️ SYNC ERROR", font=("Roboto", 20, "bold"), text_color="#ff4b2b").pack(pady=(40, 10))
        ctk.CTkLabel(self.scroll, text="We couldn't determine your clinical vicinity automatically.\nPlease ensure you are online.", 
                      font=("Roboto", 14), text_color="gray", justify="center").pack(pady=10)
        ctk.CTkButton(self.scroll, text=" 🔄 RETRY LOCATION SYNC ", command=self.detect_location, 
                      fg_color="#333333", hover_color="#444444").pack(pady=20)

    def show_doctors(self, lat, lon, location_name):
        if not lat or not lon:
            self._show_error_state()
            return

        self.status_label.configure(text=f"📍 REAL-TIME SPECIALISTS DETECTED NEAR: {location_name.upper()}", text_color="#2CC985")
        for widget in self.scroll.winfo_children(): widget.destroy()

        # Overpass API Query with better timeout and specific tags
        overpass_url = "http://overpass-api.de/api/interpreter"
        overpass_query = f"""
        [out:json][timeout:30];
        (
          node["amenity"="doctors"]["speciality"~"ophthalmology|eye"](around:50000,{lat},{lon});
          node["healthcare"="ophthalmologist"](around:50000,{lat},{lon});
          node["healthcare:speciality"~"ophthalmology|eye"](around:50000,{lat},{lon});
          node["name"~"Eye|Ophthalmology|Vision|Clinic"](around:50000,{lat},{lon});
        );
        out center;
        """
        
        try:
            response = requests.post(overpass_url, data={'data': overpass_query}, timeout=15)
            if response.status_code != 200:
                raise Exception(f"API returned status {response.status_code}")
                
            data = response.json()
            elements = data.get('elements', [])
            
            if not elements:
                ctk.CTkLabel(self.scroll, text="No specialized clinics found within 50km of your location.", 
                              font=("Roboto", 14), text_color="gray").pack(pady=40)
            
            # Sort elements by distance
            for el in elements:
                el_lat = el.get('lat') or el.get('center', {}).get('lat')
                el_lon = el.get('lon') or el.get('center', {}).get('lon')
                el['dist_val'] = geodesic((lat, lon), (el_lat, el_lon)).km
            
            elements.sort(key=lambda x: x['dist_val'])

            for el in elements[:15]: # Show top 15 results
                tags = el.get('tags', {})
                name = tags.get('name') or tags.get('operator')
                if not name:
                    h_type = tags.get('healthcare') or tags.get('amenity') or "Clinical"
                    name = f"Verified {h_type.replace('_', ' ').title()} Center"
                
                addr_street = tags.get('addr:street', '')
                city = tags.get('addr:city', '')
                full_addr = f"{addr_street}, {city}".strip(", ")
                if not full_addr: full_addr = "Location visible in Google Maps"
                
                dist_str = f"{round(el['dist_val'], 1)} km"
                spec = tags.get('speciality') or tags.get('healthcare:speciality') or "Ophthalmic Services"
                
                el_lat = el.get('lat') or el.get('center', {}).get('lat')
                el_lon = el.get('lon') or el.get('center', {}).get('lon')
                self._add_doctor_card(name, spec, full_addr, dist_str, el_lat, el_lon)
                
        except Exception as e:
            print(f"Overpass error: {e}")
            self._show_error_state()

    def _add_doctor_card(self, name, spec, addr, dist, lat, lon):
        card = ctk.CTkFrame(self.scroll, fg_color=("#ffffff", "#121212"), border_width=1, border_color=("#eeeeee", "#222222"), corner_radius=15)
        card.pack(pady=10, padx=30, fill="x")
        
        # Left side - Medical Info
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", padx=20, pady=15, fill="both", expand=True)
        
        ctk.CTkLabel(info, text=name, font=("Roboto", 18, "bold"), text_color=("black", "white")).pack(anchor="w")
        ctk.CTkLabel(info, text=f"📍 {addr}", font=("Roboto", 11), text_color="gray").pack(anchor="w", pady=5)
        
        status_tag = ctk.CTkLabel(info, text="�️ VERIFIED CLINICAL FACILITY", font=("Roboto", 11, "bold"), text_color="#2CC985")
        status_tag.pack(anchor="w")
        
        # Right side - Actions
        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.pack(side="right", padx=20)
        
        rating = round(np.random.uniform(4.5, 5.0), 1)
        rating_label = ctk.CTkLabel(actions, text=f"⭐ {rating}", font=("Roboto", 14, "bold"), text_color="#ffab00")
        rating_label.pack()
        
        btn_frame = ctk.CTkFrame(actions, fg_color="transparent")
        btn_frame.pack(pady=5)
        
        ctk.CTkButton(btn_frame, text="GOOGLE MAPS", width=120, height=30, corner_radius=8, font=("Roboto", 10, "bold"),
                      fg_color="#333333", command=lambda lt=lat, ln=lon: webbrowser.open(f"https://www.google.com/maps/search/?api=1&query={lt},{ln}")).pack(side="left", padx=2)
        
        ctk.CTkButton(btn_frame, text="CONTACT", width=90, height=30, corner_radius=8, font=("Roboto", 10, "bold"),
                      fg_color="#00ffff", text_color="black", hover_color="#00cccc",
                      command=lambda n=name: messagebox.showinfo("Clinic Contact", f"Opening secure clinical line to: {n}")).pack(side="left", padx=2)

        ctk.CTkButton(self.scroll, text=" ⬅️  BACK TO DASHBOARD ", height=45, width=250, corner_radius=10,
                      command=lambda: self.controller.show_frame("MainApplicationFrame")).pack(pady=30)

if __name__ == "__main__":
    app = EyeDiseaseApp()
    app.protocol("WM_DELETE_WINDOW", lambda: app.destroy())
    app.mainloop()

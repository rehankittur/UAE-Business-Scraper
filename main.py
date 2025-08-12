import tkinter as tk
from tkinter import ttk, messagebox
from uae_business_scraper import UAEBusinessScraper
from whatsapp_sender import WhatsAppConfig, WhatsAppSender, CampaignManager

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("UAE Business Marketing Suite")
        self.root.geometry("600x700")
        
        # Initialize components
        self.scraper = UAEBusinessScraper()
        self.setup_whatsapp()
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=5)
        
        # Create tabs
        self.scraper_tab = ttk.Frame(self.notebook)
        self.campaign_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.scraper_tab, text='Data Scraper')
        self.notebook.add(self.campaign_tab, text='WhatsApp Campaign')
        
        # Setup tabs
        self.setup_scraper_tab()
        self.setup_campaign_tab()
        
        # Data storage
        self.current_contacts = []
    
    def setup_whatsapp(self):
        # Initialize WhatsApp components with your credentials
        config = WhatsAppConfig(
            access_token="YOUR_ACCESS_TOKEN",
            phone_number_id="YOUR_PHONE_NUMBER_ID"
        )
        self.whatsapp_sender = WhatsAppSender(config)
        self.campaign_manager = CampaignManager(self.whatsapp_sender)
    
    def setup_scraper_tab(self):
        # Add the original scraper GUI elements to this tab
        self.scraper.setup_gui(self.scraper_tab, callback=self.on_scraping_complete)
    
    def setup_campaign_tab(self):
        # Template configuration
        ttk.Label(self.campaign_tab, text="Campaign Configuration", font=('Helvetica', 12, 'bold')).pack(pady=10)
        
        # Template name
        ttk.Label(self.campaign_tab, text="Template Name:").pack(pady=5)
        self.template_var = tk.StringVar()
        ttk.Entry(self.campaign_tab, textvariable=self.template_var, width=40).pack()
        
        # Campaign name
        ttk.Label(self.campaign_tab, text="Campaign Name (optional):").pack(pady=5)
        self.campaign_name_var = tk.StringVar()
        ttk.Entry(self.campaign_tab, textvariable=self.campaign_name_var, width=40).pack()
        
        # Delay between messages
        ttk.Label(self.campaign_tab, text="Delay between messages (seconds):").pack(pady=5)
        self.delay_var = tk.StringVar(value="5")
        ttk.Entry(self.campaign_tab, textvariable=self.delay_var, width=10).pack()
        
        # Status display
        self.campaign_status = tk.Text(self.campaign_tab, height=15, width=50)
        self.campaign_status.pack(pady=10)
        
        # Progress bar
        self.campaign_progress = ttk.Progressbar(self.campaign_tab, length=400, mode='determinate')
        self.campaign_progress.pack(pady=10)
        
        # Start button
        self.start_campaign_btn = ttk.Button(
            self.campaign_tab, 
            text="Start Campaign",
            command=self.start_campaign
        )
        self.start_campaign_btn.pack(pady=10)
        
        # Initially disable campaign tab
        self.notebook.tab(1, state='disabled')
    
    def on_scraping_complete(self, contacts):
        """Callback for when scraping is complete"""
        self.current_contacts = contacts
        self.notebook.tab(1, state='normal')
        self.campaign_status.delete(1.0, tk.END)
        self.campaign_status.insert(tk.END, f"Ready to send campaign to {len(contacts)} contacts\n")
        self.notebook.select(1)  # Switch to campaign tab
    
    def start_campaign(self):
        if not self.current_contacts:
            messagebox.showerror("Error", "No contacts available. Please scrape data first.")
            return
            
        template_name = self.template_var.get().strip()
        if not template_name:
            messagebox.showerror("Error", "Please enter a template name")
            return
            
        try:
            delay = int(self.delay_var.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid delay in seconds")
            return
            
        # Start campaign
        try:
            results = self.campaign_manager.start_campaign(
                contacts=self.current_contacts,
                template_name=template_name,
                campaign_name=self.campaign_name_var.get().strip() or None
            )
            
            # Update status
            self.campaign_status.delete(1.0, tk.END)
            self.campaign_status.insert(tk.END, 
                f"Campaign completed!\n"
                f"Total messages: {results['total_contacts']}\n"
                f"Successful: {results['successful']}\n"
                f"Failed: {results['failed']}\n"
            )
            
            messagebox.showinfo("Success", "Campaign completed successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Campaign failed: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()

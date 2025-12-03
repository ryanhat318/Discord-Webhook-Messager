import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from discord_webhook import DiscordWebhook
import os
import json
from tkinter import Menu


class DiscordWebhookSender:
    def __init__(self, root):
        self.root = root
        self.root.title("Discord Webhook Sender")
        self.root.geometry("600x500")
        self.root.resizable(False, False)

        # Set window icon (optional)
        try:
            self.root.iconbitmap('icon.ico')  # Place icon.ico in the same directory
        except:
            pass

        # Settings file
        self.settings_file = "settings.json"
        self.settings = self.load_settings()

        # Webhook history
        self.webhook_history = self.settings.get("webhook_history", [])
        self.current_webhook_index = -1

        self.create_widgets()
        self.create_menu()

    def load_settings(self):
        """Load settings from JSON file or create default if not exists"""
        default_settings = {
            "webhook_history": [],
            "last_used_webhook": ""
        }

        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            messagebox.showerror("Settings Error", f"Failed to load settings: {str(e)}")

        return default_settings

    def save_settings(self):
        """Save current settings to JSON file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            messagebox.showerror("Settings Error", f"Failed to save settings: {str(e)}")

    def create_menu(self):
        """Create the menu bar"""
        menubar = Menu(self.root)

        # Webhooks menu
        webhook_menu = Menu(menubar, tearoff=0)
        webhook_menu.add_command(label="Save Current Webhook", command=self.save_current_webhook)
        webhook_menu.add_command(label="Manage Webhooks", command=self.manage_webhooks)
        menubar.add_cascade(label="Webhooks", menu=webhook_menu)

        self.root.config(menu=menubar)

    def create_widgets(self):
        """Create all GUI widgets"""
        # Style configuration
        style = ttk.Style()
        style.configure('TLabel', font=('Segoe UI', 10))
        style.configure('TButton', font=('Segoe UI', 10))
        style.configure('TEntry', font=('Segoe UI', 10))
        style.configure('TCombobox', font=('Segoe UI', 10))

        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Webhook URL selection
        ttk.Label(main_frame, text="Webhook URL:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        self.webhook_var = tk.StringVar()
        self.webhook_combobox = ttk.Combobox(
            main_frame,
            textvariable=self.webhook_var,
            width=67,
            values=self.webhook_history
        )
        self.webhook_combobox.grid(row=1, column=0, columnspan=2, pady=(0, 5))
        self.webhook_combobox.bind("<<ComboboxSelected>>", self.on_webhook_select)

        # Webhook navigation buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(0, 10))

        self.prev_button = ttk.Button(
            button_frame,
            text="◄ Previous",
            command=self.prev_webhook,
            width=10
        )
        self.prev_button.pack(side=tk.LEFT, padx=2)

        self.next_button = ttk.Button(
            button_frame,
            text="Next ►",
            command=self.next_webhook,
            width=10
        )
        self.next_button.pack(side=tk.LEFT, padx=2)

        # Optional fields frame
        optional_frame = ttk.LabelFrame(main_frame, text="Optional Fields", padding="10")
        optional_frame.grid(row=3, column=0, columnspan=2, sticky=tk.EW, pady=(0, 10))

        # Username
        ttk.Label(optional_frame, text="Custom Username:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.username = ttk.Entry(optional_frame, width=40)
        self.username.grid(row=1, column=0, pady=(0, 10))

        # Avatar URL
        ttk.Label(optional_frame, text="Custom Avatar URL:").grid(row=0, column=1, sticky=tk.W, pady=(0, 5))
        self.avatar_url = ttk.Entry(optional_frame, width=40)
        self.avatar_url.grid(row=1, column=1, pady=(0, 10))

        # Message
        ttk.Label(main_frame, text="Message:").grid(row=4, column=0, sticky=tk.W, pady=(0, 5))
        self.message = tk.Text(main_frame, width=70, height=10, font=('Segoe UI', 10))
        self.message.grid(row=5, column=0, columnspan=2, pady=(0, 15))

        # Send button
        self.send_button = ttk.Button(main_frame, text="Send Message", command=self.send_message)
        self.send_button.grid(row=6, column=0, columnspan=2)

        # Status bar
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        self.status_bar.grid(row=7, column=0, columnspan=2, sticky=tk.EW, pady=(10, 0))

        # Load last used webhook if available
        if self.settings.get("last_used_webhook"):
            self.webhook_var.set(self.settings["last_used_webhook"])

    def on_webhook_select(self, event):
        """When a webhook is selected from the dropdown"""
        self.current_webhook_index = self.webhook_history.index(self.webhook_var.get())

    def prev_webhook(self):
        """Navigate to previous webhook in history"""
        if not self.webhook_history:
            return

        if self.current_webhook_index <= 0:
            self.current_webhook_index = len(self.webhook_history) - 1
        else:
            self.current_webhook_index -= 1

        self.webhook_var.set(self.webhook_history[self.current_webhook_index])

    def next_webhook(self):
        """Navigate to next webhook in history"""
        if not self.webhook_history:
            return

        if self.current_webhook_index >= len(self.webhook_history) - 1:
            self.current_webhook_index = 0
        else:
            self.current_webhook_index += 1

        self.webhook_var.set(self.webhook_history[self.current_webhook_index])

    def save_current_webhook(self):
        """Save the currently entered webhook to history"""
        webhook_url = self.webhook_var.get().strip()

        if not webhook_url:
            messagebox.showerror("Error", "Webhook URL cannot be empty!")
            return

        if webhook_url not in self.webhook_history:
            self.webhook_history.append(webhook_url)
            self.webhook_combobox['values'] = self.webhook_history
            self.settings["webhook_history"] = self.webhook_history
            self.save_settings()
            messagebox.showinfo("Saved", "Webhook URL saved to history!")
        else:
            messagebox.showinfo("Info", "This webhook is already in your history")

    def manage_webhooks(self):
        """Open a dialog to manage saved webhooks"""
        if not self.webhook_history:
            messagebox.showinfo("Info", "No webhooks saved yet")
            return

        # Create a new top-level window
        manage_window = tk.Toplevel(self.root)
        manage_window.title("Manage Webhooks")
        manage_window.geometry("500x300")
        manage_window.resizable(False, False)

        # Listbox to display webhooks
        listbox = tk.Listbox(manage_window, width=80, height=10, font=('Segoe UI', 10))
        listbox.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        # Populate listbox
        for webhook in self.webhook_history:
            # Display only the first and last part of the URL for privacy
            parts = webhook.split('/')
            display_text = f"{parts[2]}.../{parts[-1]}" if len(parts) > 3 else webhook
            listbox.insert(tk.END, display_text)

        # Button frame
        button_frame = ttk.Frame(manage_window)
        button_frame.pack(pady=5)

        # Delete button
        delete_button = ttk.Button(
            button_frame,
            text="Delete Selected",
            command=lambda: self.delete_webhook(listbox, manage_window)
        )
        delete_button.pack(side=tk.LEFT, padx=5)

        # Close button
        close_button = ttk.Button(
            button_frame,
            text="Close",
            command=manage_window.destroy
        )
        close_button.pack(side=tk.LEFT, padx=5)

    def delete_webhook(self, listbox, window):
        """Delete selected webhook from history"""
        selection = listbox.curselection()
        if not selection:
            messagebox.showerror("Error", "No webhook selected!")
            return

        index = selection[0]
        del self.webhook_history[index]
        self.settings["webhook_history"] = self.webhook_history
        self.save_settings()

        # Update the combobox
        self.webhook_combobox['values'] = self.webhook_history

        # If we deleted the currently selected webhook, clear the field
        if self.webhook_var.get() not in self.webhook_history:
            self.webhook_var.set("")

        # Update the listbox
        listbox.delete(index)

        if not self.webhook_history:
            window.destroy()

    def send_message(self):
        """Handle message sending to Discord"""
        webhook_url = self.webhook_var.get().strip()
        username = self.username.get().strip() or None
        avatar_url = self.avatar_url.get().strip() or None
        message = self.message.get("1.0", tk.END).strip()

        if not webhook_url:
            messagebox.showerror("Error", "Webhook URL is required!")
            return

        if not message:
            messagebox.showerror("Error", "Message cannot be empty!")
            return

        try:
            self.send_button.config(state=tk.DISABLED)
            self.status_var.set("Sending message...")
            self.root.update()

            # Save this as the last used webhook
            self.settings["last_used_webhook"] = webhook_url
            self.save_settings()

            # Add to history if not already there
            if webhook_url not in self.webhook_history:
                self.webhook_history.append(webhook_url)
                self.webhook_combobox['values'] = self.webhook_history
                self.settings["webhook_history"] = self.webhook_history
                self.save_settings()

            webhook = DiscordWebhook(
                url=webhook_url,
                content=message,
                username=username,
                avatar_url=avatar_url
            )

            response = webhook.execute()

            if response.status_code == 200:
                self.status_var.set("Message sent successfully!")
                self.message.delete("1.0", tk.END)
            else:
                self.status_var.set(f"Error: Discord API returned status code {response.status_code}")
                messagebox.showerror("Error",
                                     f"Failed to send message. Status code: {response.status_code}\nResponse: {response.text}")

        except Exception as e:
            self.status_var.set(f"Error: {str(e)}")
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

        finally:
            self.send_button.config(state=tk.NORMAL)


if __name__ == "__main__":
    root = tk.Tk()
    app = DiscordWebhookSender(root)
    root.mainloop()
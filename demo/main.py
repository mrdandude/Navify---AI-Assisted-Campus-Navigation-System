import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os

class Application(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simple UI")
        self.geometry("400x300")  # Increased window size
        self.resizable(False, False)

        # Base path for hdFloorPlans folder
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.base_path = os.path.join(script_dir, "hdFloorPlans")

        # Fetch building names from hdFloorPlans folder
        self.building_names = self.get_building_names()

        # Variables to store user selections
        self.start_position = tk.StringVar()
        self.end_position = tk.StringVar()
        self.transportation_mode = tk.StringVar(value="Walking")
        self.safe_mode = tk.StringVar(value="On")

        # Options for transportation mode and safe mode
        modes = ["Walking", "Biking"]
        safe_options = ["On", "Off"]

        # Start position dropdown
        ttk.Label(self, text="Start position:").pack(pady=5)
        self.start_combo = ttk.Combobox(self, textvariable=self.start_position, values=self.building_names, state='readonly')
        self.start_combo.pack()

        # End position dropdown
        ttk.Label(self, text="End position:").pack(pady=5)
        self.end_combo = ttk.Combobox(self, textvariable=self.end_position, values=self.building_names, state='readonly')
        self.end_combo.pack()

        # Transportation Mode selector
        ttk.Label(self, text="Transportation Mode:").pack(pady=5)
        frame_mode = ttk.Frame(self)
        frame_mode.pack()
        for mode in modes:
            ttk.Radiobutton(frame_mode, text=mode, variable=self.transportation_mode, value=mode).pack(side=tk.LEFT)

        # Safe Mode selector
        ttk.Label(self, text="Safe Mode:").pack(pady=5)
        frame_safe = ttk.Frame(self)
        frame_safe.pack()
        for option in safe_options:
            ttk.Radiobutton(frame_safe, text=option, variable=self.safe_mode, value=option).pack(side=tk.LEFT)

        # Next Button
        ttk.Button(self, text="Next", command=self.on_next).pack(pady=15)

    def get_building_names(self):
        """
        Scans the hdFloorPlans folder for .png files and extracts building names.
        Ensures that 'Outdoor' is always included.
        """
        if not os.path.exists(self.base_path):
            messagebox.showerror("Folder Error", f"Folder 'hdFloorPlans' not found in {self.base_path}")
            self.destroy()
            return []

        files = os.listdir(self.base_path)
        building_names = []
        for file in files:
            if file.lower().endswith('.png'):
                name = os.path.splitext(file)[0]
                building_names.append(name)

        # Ensure 'Outdoor' exists
        if "Outdoor" not in building_names:
            messagebox.showerror("Missing Building", "'Outdoor.png' is missing in 'hdFloorPlans' folder.")
            self.destroy()
            return []

        return building_names

    def on_next(self):
        # Get the selected options
        start = self.start_position.get()
        end = self.end_position.get()

        # Validate selections
        if not start or not end:
            messagebox.showerror("Selection Error", "Please select both start and end positions.")
            return

        # Proceed to display images
        print(f"Selected start: {start}, end: {end}")
        self.withdraw()  # Hide the main window
        ImageDisplay(self, start, end)


class ImageDisplay(tk.Toplevel):
    def __init__(self, master, start, end):
        super().__init__(master)
        self.title("Image Display")
        self.click_positions = []
        self.current_step = 1  # 1 for start, 2 for end

        # Base path for hdFloorPlans folder
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.base_path = os.path.join(script_dir, "hdFloorPlans")

        # Keep references to Image objects to prevent them from being closed
        self.loaded_images = []      # To keep Image objects open
        self.photo_images = []       # To keep PhotoImage objects referenced

        # Initialize UI components
        self.init_ui(start, end)

    def init_ui(self, start, end):
        # Text Label
        self.text_label = ttk.Label(self, text="Select start position", font=("Helvetica", 14))
        self.text_label.pack(pady=10)

        # Canvas for image and marker
        self.canvas = tk.Canvas(self, bg="grey")
        self.canvas.pack()

        # Confirm Button
        self.confirm_button = ttk.Button(self, text="Confirm", command=self.on_confirm, state=tk.DISABLED)
        self.confirm_button.pack(pady=10)

        # Determine images to display
        if start == end:
            self.images_to_display = [start, start]
        else:
            self.images_to_display = [start, end]

        # Load images
        self.load_images()

        # Initialize marker
        self.marker = None
        self.selected_position = None

        # Bind click event
        self.canvas.bind("<Button-1>", self.on_click)

        # Handle window closing
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def load_images(self):
        """
        Loads the images based on the selected start and end positions.
        """
        for image_name in self.images_to_display:
            image_path = os.path.join(self.base_path, f"{image_name}.png")
            #print(f"Loading image: {image_path}")
            if not os.path.exists(image_path):
                messagebox.showerror("Image Error", f"Image '{image_name}.png' not found in 'hdFloorPlans' folder.")
                self.on_close()
                return
            try:
                img = Image.open(image_path)
                # Resize image if too large
                max_size = (800, 600)
                img.thumbnail(max_size, Image.Resampling.LANCZOS)  # Updated for Pillow 10+
                photo = ImageTk.PhotoImage(img)
                self.loaded_images.append(img)        # Keep the Image object open
                self.photo_images.append(photo)       # Keep the PhotoImage object referenced
            except Exception as e:
                messagebox.showerror("Image Error", f"Failed to load '{image_name}.png': {e}")
                self.on_close()
                return

        # Display the first image
        self.display_image(0)

    def display_image(self, index):
        """
        Displays the image at the specified index.
        """
        self.canvas.delete("all")  # Clear previous image and markers
        img = self.photo_images[index]
        self.canvas.config(width=img.width(), height=img.height())
        self.canvas_image = self.canvas.create_image(0, 0, anchor=tk.NW, image=img)
        self.marker = None
        self.selected_position = None
        self.confirm_button.config(state=tk.DISABLED)
        # Update text label based on step
        if self.current_step == 1:
            self.text_label.config(text="Select start position")
        elif self.current_step == 2:
            self.text_label.config(text="Select end position")

    def on_click(self, event):
        """
        Handles click events on the image canvas.
        Places or moves a marker and stores the relative position.
        """
        x, y = event.x, event.y
        img = self.photo_images[self.current_step - 1]
        img_width = img.width()
        img_height = img.height()

        # Calculate relative coordinates
        rel_x = x / img_width  # Relative X-coordinate (0.0 to 1.0)
        rel_y = y / img_height  # Relative Y-coordinate (0.0 to 1.0)

        # Store the relative coordinates
        self.selected_position = (rel_x, rel_y)
        self.confirm_button.config(state=tk.NORMAL)

        # Remove existing marker
        if self.marker:
            self.canvas.delete(self.marker)

        # Draw new marker (a red circle)
        r = 5  # radius
        self.marker = self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="red", outline="")

    def on_confirm(self):
        """
        Handles the confirmation of the selected position.
        Prints the selected position and moves to the next step or completes the process.
        """
        if not self.selected_position:
            messagebox.showerror("Selection Error", "Please select a position before confirming.")
            return

        # Retrieve the current building name
        building_name = self.images_to_display[self.current_step - 1]

        # Print the output in the desired format
        #print([building_name, self.selected_position])

        # Store the position based on the current step
        if self.current_step == 1:
            self.click_positions.append([building_name, self.selected_position])
            print(f"Start position on {building_name} recorded at: {self.selected_position}")
            self.current_step = 2
            self.display_image(1)  # Display the second image
        elif self.current_step == 2:
            self.click_positions.append([building_name, self.selected_position])
            print(f"End position on {building_name} recorded at: {self.selected_position}")
            # All selections done, show popup
            messagebox.showinfo("Info", "Shortest path calculations have not been implemented.")
            self.on_close()

    def on_close(self):
        """
        Handles the closing of the ImageDisplay window.
        """
        self.destroy()
        self.master.deiconify()


if __name__ == "__main__":
    app = Application()
    app.mainloop()

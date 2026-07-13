#import libraries
from tkinter import Tk, Label, Frame 
from PIL import Image, ImageTk
import os
import io

MEMORY_SIZE = 2048000
PROCESS_VIRTUAL_MEMORY_SIZE = 1024000

physical_memory = bytearray(MEMORY_SIZE)
process_A_memory = bytearray(PROCESS_VIRTUAL_MEMORY_SIZE)
process_B_memory = bytearray(PROCESS_VIRTUAL_MEMORY_SIZE)

def load_bmp_to_array(bmp_file_path):
    #opens BMP and read directly, assuming we'll use the header to get width/height later if needed
    with open(bmp_file_path, 'rb') as file:
        bmp_data = file.read()
    return bmp_data

def get_bmp_dimensions(bmp_data):
    #Extract the width and height from a BMP file data
    width = int.from_bytes(bmp_data[18:22], 'little')
    height = int.from_bytes(bmp_data[22:26], 'little')
    return width, height

def create_white_bmp(width, height):
    #create a white BMP image and return as byte data
    #create a white new image
    image = Image.new("RGB", (width, height), "white")

    #save the image to a byte stream as BMP
    with io.BytesIO() as byte_io:
        image.save(byte_io, format="BMP")
        return byte_io.getvalue()
    
def calculate_row_padding(width):
    #calculate the necessary row padding for BMP images (rows are padded to the nearest multiple of 4 bytes)
    bytes_per_pixel = 3 #assuming the image is in RGB format
    bytes_per_row = width * bytes_per_pixel
    padding = (4 - (bytes_per_row % 4)) % 4 #padding to the nearest multiple of 4 bytes
    return bytes_per_row + padding

def store_white_image_to_memory(width, height, process_letter):
    white_bmp_data = create_white_bmp(width, height)
    if len(white_bmp_data) > PROCESS_VIRTUAL_MEMORY_SIZE:
        raise ValueError("Not enough memory allocated")
    
    if process_letter == 'A':
        process_A_memory[:len(white_bmp_data)] = white_bmp_data
    else:
         process_B_memory[:len(white_bmp_data)] = white_bmp_data

    return len(white_bmp_data)      #return the length of the BMP data stored

def increamental_load_to_memory(data, start_position, process_letter, chunck_size=5000):
    #increamentally load pixel data into physical_memory after the BMP header
    pixel_data_offset = 54 #BMP header is typically 54 bytes
    start = pixel_data_offset + start_position
    end_position = min(start + chunck_size, len(data))

    if process_letter == 'A':
        process_A_memory[start:end_position] = data[start:end_position]
    else:
        process_B_memory[start:end_position] = data[start:end_position]

    return end_position - pixel_data_offset #adjust returned position to account for header 

def run_program(title, master, image_data, width, height, process_letter):
    frame = Frame(master, borderwidth=2, relief='groove')
    frame.pack(side='left', expand=True, fill='both', padx=10, pady=10)
    frame_title = Label(frame, text=title)
    frame_title.pack(side='top')

    #initialize with a white BMP image
    bmp_length = store_white_image_to_memory(width, height, process_letter)
    label = Label(frame, borderwidth=2, relief='solid')
    label.pack()

    def update_image():
        end_position = [0] # initialize position for pixel data
        total_length = width * height * 3 + 54 #adjust for RGB and header

        def perform_update():
            if end_position[0] < total_length - 54: #Subtract header size from total length
                end_position[0] = increamental_load_to_memory(image_data,end_position[0], process_letter)
                update_image_from_memory(total_length, label, process_letter)
                label.after(100, perform_update) #schedule the next update
            else:
                print("FInishes loading the image data")

        perform_update()

    label.after(1000, update_image) # delay initial update to see the white image first

def update_image_from_memory(length, label, process_letter):
    if process_letter == 'A':
        image_data = process_A_memory[:length]
    else:
        image_data = process_B_memory[:length]

    image = Image.open(io.BytesIO(image_data))
    photo = ImageTk.PhotoImage(image)
    label.config(image=photo)
    label.image = photo

def main():
    root = Tk()
    root.title("My Computer")
    process_A_data = load_bmp_to_array('heaven_on_earth.bmp')
    process_B_data = load_bmp_to_array('no_church_in_the_wild.bmp')

    width, height = get_bmp_dimensions(process_A_data)

    run_program("Program A", root, process_A_data, width, height, 'A')
    input("Press Enter to execute Program B...")
    run_program("Program B", root, process_B_data, width, height, 'B')

    root.mainloop()

if __name__ == "__main__":
    main()
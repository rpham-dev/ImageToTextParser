from paddleocr import PaddleOCR
from PIL import Image, ImageDraw
import re
import pprint
from datetime import date
import os
from os import listdir

class Equip:
    def __init__(self, name, strength, dex, intelligence, luk, watk, matk, slots, price, dateFound):
        self.name = name
        self.strength = strength
        self.dex = dex
        self.intelligence = intelligence
        self.luk = luk
        self.watk = watk
        self.matk = matk
        self.slots = slots
        self.price = price
        self.dateFound = dateFound

def recognize_text(image_path):
    # Create an instance of the PaddleOCR text detector and recognizer
    ocr = PaddleOCR(use_gpu=True, use_angle_cls=False, lang='en')
    e1 = Equip('', 0,0,0,0,0,0,0,0,0)
    shopList = []
    shopPrices = []
    offsetRanges = [[0,166],[169,252],[255,338],[341,424],[427,510]]
    try:
        print("Processing")
        # Perform text recognition on the image
        result = ocr.ocr(image_path, cls=False)
        print("Processed!")

        # Extract and print the recognized text
        print("Recognized Text and Coordinates:")
        for line in result:
            for word_info in line:
                text = word_info[1]
                bbox = word_info[0]
                x_min = list(map(int, bbox[0]))[0]
                y_min = list(map(int, bbox[1]))[1]
                x_max = list(map(int, bbox[2]))[0]
                y_max = list(map(int, bbox[3]))[1]

                # Filters for PaddleOCR inaccuracy
                # text1 = re.sub("\(.*?\)","", str(text[0]))
                text1 = text[0]
                if "(" in text1:
                    text1 = text1[0:text1.find("(")]
                text1.strip()
                if text1.startswith("+"):
                    text1 = text1[1:]
                
                # Items in shop
                if x_min in range(95,110) and y_max < 463:
                    # text1 = text1[0:text1.find("mesos") if text1.find("mesos") != -1 else len(text1)]
                    if text1.find("mesos") != -1:
                        text1 = text1[0:text1.find("mesos")].strip()
                        text1 = text1.replace(',', '')
                        text1 = text1.replace('.', '')
                        shopPrices.append(int(text1))
                    else:
                        shopList.append(text1)
                    print(f'Left side: {text1}')
                    
                # Hovered Item
                if x_min > 150:
                    print(f'Right side: {text1}')
                    hovered_item = True
                    # Match Hovered item name to shop list
                    try:
                        shopListIndex = shopList.index(text1)
                        e1.name = text1
                        e1.price = shopPrices[shopListIndex]
                        hoveredItemOffset = x_min
                        e1.dateFound = date.today()
                        
                    except ValueError:
                        pass
                    
                #     if x_min in range(hoveredItemOffset-10,hoveredItemOffset+10) and text1 != e1.name:
                #         num = last_number(text1)
                #         if num is None:
                #             print(f'No number for line: {text1}')
                #         elif "STR" in text1:
                #             e1.strength = num
                #         elif "DEX" in text1:
                #             e1.dex = num
                #         elif "INT" in text1:
                #             e1.intelligence = num
                #         elif "LUK" in text1:
                #             e1.luk = num
                #         elif "UPGRADES" in text1:
                #             e1.slots = num

        # Draw bounding boxes around the recognized text and save the image
        draw_bounding_boxes(image_path, result)
        print(f'name: {e1.name}\nstrength: {e1.strength}\ndex: {e1.dex}\nintelligence: {e1.intelligence}\nluk: {e1.luk}\nwatk: {e1.watk}\nmatk: {e1.matk}\nslots: {e1.slots}\nprice: {e1.price}\ndateFound: {e1.dateFound}')


    except Exception as e:
        print("Error:", str(e))

def last_number(s):
    try:
        if "UPGRADES" in s:
            s = s.replace("O","0")
        return re.findall(r'\d+', s)[-1]
    except IndexError:
        return None

def draw_bounding_boxes(image_path, result):
    # Open the image using PIL
    image = Image.open(image_path)

    # Create a drawing object
    draw = ImageDraw.Draw(image)

    # Draw bounding boxes around each recognized text
    for line in result:
        for word_info in line:
            
            bbox = word_info[0]
            # print(bbox)
            x_min = list(map(int, bbox[0]))[0]
            y_min = list(map(int, bbox[1]))[1]
            x_max = list(map(int, bbox[2]))[0]
            y_max = list(map(int, bbox[3]))[1]
            # print('Drawing...')
            # print(f"x_min: {x_min}, y_min: {y_min}, x_max: {x_max}, y_max: {y_max}")
            # print()
            # Draw the rectangle around the detected text
            draw.rectangle([x_min, y_min, x_max, y_max], outline="red", width=2)

    # Save the image with bounding boxes
    # print("Saving...")
    image.save("image_with_bounding_boxes.png")

if __name__ == "__main__":
    # Replace "path_to_your_image.png" with the actual path to your image file
    dir_path = os.path.dirname(os.path.realpath(__file__))
    image_path = os.listdir(dir_path + "/output_frames")
    for image in image_path:
        print(image)
        recognize_text(dir_path + "/output_frames/" + image)

from mainui import Ui_Form as main_ui_form

from Uis.baseui import Ui_Form as base_ui_form
from Uis.bodyMods import Ui_Form as bodyMods_ui_form
from Uis.Merchandise import Ui_Form as Merchandise_ui_form
from Uis.EditStyle import Ui_Form as EditStyle_ui_form
from Uis.SelectItem import Ui_Form as selectItem_ui_form

from mesh_manager import QtModel, QtModelWidget

from PyQt5 import QtCore, QtGui, QtWidgets, Qt
from controller_handler import ControllerThread
from QtTitleBarManager import windowmanager
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
import os
import time
import json
import sqlite3
from S3RecipeHandler.Recipe import Recipe
import math
import numpy as np

with open("settings.json","r") as file:
    settings = json.loads(file.read())
    file.close()


#custom elements
class ui_frame(QtWidgets.QWidget):
    down_signal = QtCore.pyqtSignal()
    up_signal = QtCore.pyqtSignal()
    left_signal = QtCore.pyqtSignal()
    right_signal = QtCore.pyqtSignal()
    click_signal = QtCore.pyqtSignal()
    back_signal = QtCore.pyqtSignal()
    reset_signal = QtCore.pyqtSignal()
    click_signal = QtCore.pyqtSignal()
    toggle_clothing_signal = QtCore.pyqtSignal()

    def __init__(self,parent_ui=None, parent=None, flags=QtCore.Qt.WindowFlags()):
        super().__init__(parent, flags)
        self.input_delay = 0.2
        self.parent_ui:main_ui = parent_ui
        self.last_input = time.time()
        self.player = QMediaPlayer()

        self.conn = sqlite3.connect("data.db")
        self.row_factory = sqlite3.Row 
        self.c = self.conn.cursor()

        self.down_signal.connect(self.down)
        self.up_signal.connect(self.up)
        self.left_signal.connect(self.left)
        self.right_signal.connect(self.right)
        self.click_signal.connect(self.click)
        self.back_signal.connect(self.back)
        self.reset_signal.connect(self.reset)
        self.click_signal.connect(self.click)
        self.toggle_clothing_signal.connect(self.toggle_clothing)

    def play_sound(self, file):
        path = f"{self.cwd}/assets/audio/{file}"
        url = QtCore.QUrl.fromLocalFile(path)
        self.player.setMedia(QMediaContent(url))
        self.player.setVolume(settings["volume"])
        self.player.play()

    def can_input(self):
        now = time.time()
        if now - self.last_input < self.input_delay:
            return False
        self.last_input = now
        return True

    def up(self):
        if not self.can_input():
            return False
        return True
    
    def down(self):
        if not self.can_input():
            return False
        return True

    def left(self):
        if not self.can_input():
            return False
        return True

    def right(self):
        if not self.can_input():
            return False
        return True

    def click(self):
        if not self.can_input():
            return False
        return True

    def back(self):
        if not self.can_input():
            return False
        return True
    
    def reset(self):
        if not self.can_input():
            return False
        return True
    
    def toggle_clothing(self):
        if not self.can_input():
            return False
        return True

class selectable_item_frame(QtWidgets.QFrame):
    thumbnail = ""
    ingame_name = ""
    gender = ""
    section = ""
    mat_id = ""


    def parse_data(self, data):
        self.thumbnail = data[5]
        self.ingame_name = data[2]
        self.gender = data[3]
        self.section = data[4]
        self.mat_id = data[1]

        
    


#ui frames
class base_ui(ui_frame,QtWidgets.QWidget,base_ui_form):
    def setupUi(self, Form):
        super().setupUi(Form)
        self.cwd = os.getcwd().replace("\\","/")
        self.tab_bg.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/base/bg.png"))
        self.text_glow.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/text_glow.png"))



        for i in self.editor_cont.children():
            i:QtWidgets.QFrame
            if "_arrows" in i.objectName():
                left:QtWidgets.QLabel = i.children()[0]
                right:QtWidgets.QLabel = i.children()[1]

                left.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/arrow left.png"))
                right.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/arrow right.png"))


        self.select_order = [
        self.BodyMods,
        self.Merchandise,
        self.EditStyle,
        self.Trucks,
        self.Wheels,

        ]
        
        self.setObjectName("base_ui")
        self.selected_item = None
        prev_selected = self.parent_ui.get_current_selection(self.objectName())

        for selectable_label in self.Selectable.children():
            selectable_label:QtWidgets.QLabel
            if prev_selected == selectable_label.text():
                self.selected_item = selectable_label

        if self.selected_item == None:
            self.selected_item:QtWidgets.QLabel = self.BodyMods
        
        self.select_item()


        self.Selectable:QtWidgets.QLabel = self.Selectable
        for child in self.Selectable.findChildren(QtWidgets.QWidget):
            font = child.font()
            font.setLetterSpacing(QtGui.QFont.PercentageSpacing, 93)
            child.setFont(font)

        self.events()
    
    def events(self):
        self.trucks_progress_bar.valueChanged.connect(lambda: self.progress_bar_change("truck"))
        self.wheels_progress_bar.valueChanged.connect(lambda: self.progress_bar_change("wheel"))

    def progress_bar_change(self,type):
        progress_bar:QtWidgets.QProgressBar = getattr(self, f"{type}s_progress_bar")
        current_val = progress_bar.value()

        label:QtWidgets.QLabel = getattr(self, f"{type}_settings")
        trucks = ["Loose","Medium","Tight"]
        wheels = ["Soft","Medium","Hard"]

        
        if 0 <= current_val <= 3:
            index = 0

        elif 4 <= current_val <= 7:
            index = 1

        elif 8 <= current_val <= 10:
            index = 2


        if type == "truck":
            label.setText(trucks[index])

        elif type == "wheel":
            label.setText(wheels[index])


    def up(self):
        if super().up():
            
            index = self.select_order.index(self.selected_item)
            try:
                self.selected_item = self.select_order[index-1]
                self.select_item()
            except:
                self.selected_item = self.select_order[-1]
                self.select_item()

            self.play_sound("move.wav")
          
    def down(self):
        if super().down():
            
            index = self.select_order.index(self.selected_item)
            try:
                self.selected_item = self.select_order[index+1]
                self.select_item()
            except:
                self.selected_item = self.select_order[0]
                self.select_item()
            
            self.play_sound("move.wav")

    def left(self):
        if super().left():
            if self.selected_item == self.Trucks:
                self.trucks_progress_bar:QtWidgets.QProgressBar
                current_val = self.trucks_progress_bar.value()
                if current_val != 0:
                    self.trucks_progress_bar.setValue(current_val-1)
                    self.play_sound("down progress.wav")
            
            elif self.selected_item == self.Wheels:
                self.wheels_progress_bar:QtWidgets.QProgressBar
                current_val = self.wheels_progress_bar.value()
                if current_val != 10:
                    self.wheels_progress_bar.setValue(current_val-1)
                    self.play_sound("down progress.wav")
    
    def right(self):
        if super().right():
            if self.selected_item == self.Trucks:
                self.trucks_progress_bar:QtWidgets.QProgressBar
                current_val = self.trucks_progress_bar.value()
                if current_val != 10:
                    self.trucks_progress_bar.setValue(current_val+1)
                    self.play_sound("up progress.wav")

            elif self.selected_item == self.Wheels:
                self.wheels_progress_bar:QtWidgets.QProgressBar
                current_val = self.wheels_progress_bar.value()
                if current_val != 10:
                    self.wheels_progress_bar.setValue(current_val+1)
                    self.play_sound("up progress.wav")

    def click(self):
        if super().click():
            selected = self.selected_item.text()
            self.play_sound("click.wav")

            if selected == "Body Mods":
                self.parent_ui.tab_selector(1)
            elif selected == "Merchandise":
                self.parent_ui.tab_selector(2)
            elif selected == "Edit Style":
                self.parent_ui.tab_selector(3)

    def select_item(self):
        self.parent_ui.set_current_selection(self.objectName(), self.selected_item.text())
        
        note_data = {
        "Body Mods":"Body Mods has all your plastic surgery needs.",
        "Merchandise":"Find some new clothing, boards and accessories in Merchandise.",
        "Edit Style":"Edit your gestures and stance.",
        "Trucks":"Looser trucks allow sharper turns but wobble more at hiqh speeds. For the craziest downhill tighten those trucks!",
        "Wheels":"Softer wheels will grip better while hard wheels let you slide more."
        }

        text_glow_y = self.selected_item.geometry().y() - 43
        text_glow_width = self.selected_item.geometry().width() + 100

        self.description:QtWidgets.QLabel
        self.description.setText(note_data[self.selected_item.text()])

        self.text_glow.setGeometry(QtCore.QRect(-30, text_glow_y, text_glow_width, 141))

        self.trucks_progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 0px;
                background-color: transparent;  /* transparent background */
                text-align: center;
                height: 24px;  /* bar thickness */
                color: transparent; /* hide percentage text */
            }

            QProgressBar::chunk {
                background-color: #366a91;   /* highlighted color (filled) */
                width: 19px;                 /* width of each segment */
                margin: 3px;                 /* spacing between segments */
            }

            QProgressBar::add-page {
                background-color: #FF0000;   /* inactive color (unfilled) */
                width: 19px;
                margin: 3px;
            }

            """)
        self.truck_settings.setStyleSheet("""
            color: rgb(14, 69, 111);
            font-size:18pt;
            """)
        self.wheels_progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 0px;
                background-color: transparent;  /* transparent background */
                text-align: center;
                height: 24px;  /* bar thickness */
                color: transparent; /* hide percentage text */
            }

            QProgressBar::chunk {
                background-color: #366a91;   /* highlighted color (filled) */
                width: 19px;                 /* width of each segment */
                margin: 3px;                 /* spacing between segments */
            }

            QProgressBar::add-page {
                background-color: #FF0000;   /* inactive color (unfilled) */
                width: 19px;
                margin: 3px;
            }

            """)
        self.wheel_settings.setStyleSheet("""
            color: rgb(14, 69, 111);
            font-size:18pt;
            """)
        self.trucks_arrows.setGeometry(QtCore.QRect(25000, 265, 351, 91))
        self.wheel_arrows.setGeometry(QtCore.QRect(25000, 265, 351, 91))


        for i in self.Selectable.children():
            i.setStyleSheet("""
        color: rgb(56, 85, 112);
        font-size:22pt;
        """)
            
    
        self.selected_item.setStyleSheet("""
        color: rgb(209, 233, 255);
        font-size:22pt;
        """)

        if self.selected_item == self.Trucks:
            self.trucks_progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 0px;
                background-color: transparent;  /* transparent background */
                text-align: center;
                height: 24px;  /* bar thickness */
                color: transparent; /* hide percentage text */
            }

            QProgressBar::chunk {
                background-color: #9fd2ff;   /* highlighted color (filled) */
                width: 19px;                 /* width of each segment */
                margin: 3px;                 /* spacing between segments */
            }

            QProgressBar::add-page {
                background-color: #FF0000;   /* inactive color (unfilled) */
                width: 19px;
                margin: 3px;
            }

            """)
            self.truck_settings.setStyleSheet("""
            color: #2a9cf4;
            font-size:18pt;
            """)
            self.trucks_arrows:QtWidgets.QLabel
            self.trucks_arrows.setGeometry(QtCore.QRect(-64, 264, 431, 91))

        elif self.selected_item == self.Wheels:
            self.wheels_progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 0px;
                background-color: transparent;  /* transparent background */
                text-align: center;
                height: 24px;  /* bar thickness */
                color: transparent; /* hide percentage text */
            }

            QProgressBar::chunk {
                background-color: #9fd2ff;   /* highlighted color (filled) */
                width: 19px;                 /* width of each segment */
                margin: 3px;                 /* spacing between segments */
            }

            QProgressBar::add-page {
                background-color: #FF0000;   /* inactive color (unfilled) */
                width: 19px;
                margin: 3px;
            }

            """)
            self.wheel_settings.setStyleSheet("""
            color: #2a9cf4;
            font-size:18pt;
            """)
            self.wheel_arrows.setGeometry(QtCore.QRect(-65, 362, 431, 91))

class bodyMods_ui(ui_frame,QtWidgets.QWidget,bodyMods_ui_form):
    def setupUi(self, Form):
        super().setupUi(Form)
        self.cwd = os.getcwd().replace("\\","/")
        self.tab_bg.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/bodyMods/base.png"))
        self.text_glow.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/text_glow.png"))

        self.setObjectName("bodymods_ui")
        self.selected_item = None
        prev_selected = self.parent_ui.get_current_selection(self.objectName())

        for selectable_label in self.Selectable.children():
            selectable_label:QtWidgets.QLabel
            if prev_selected == selectable_label.text():
                self.selected_item = selectable_label

        if self.selected_item == None:
            self.selected_item:QtWidgets.QLabel = self.BodyShape
        
        self.select_item()

        self.select_order = [
        self.Gender,
        self.Skin,
        self.Hair,
        self.BodyShape,
        self.FacialMods,
        self.UpperTattoo,
        self.LowerTattoo,
        ]
        


        self.Selectable:QtWidgets.QLabel = self.Selectable
        for child in self.Selectable.findChildren(QtWidgets.QWidget):
            font = child.font()
            font.setLetterSpacing(QtGui.QFont.PercentageSpacing, 93)
            child.setFont(font)

        self.events()
    
    def events(self):
        pass

    def up(self):
        if super().up():
            
            index = self.select_order.index(self.selected_item)
            try:
                self.selected_item = self.select_order[index-1]
                self.select_item()
            except:
                self.selected_item = self.select_order[-1]
                self.select_item()

            self.play_sound("move.wav")
          
    def down(self):
        if super().down():
            
            index = self.select_order.index(self.selected_item)
            try:
                self.selected_item = self.select_order[index+1]
                self.select_item()
            except:
                self.selected_item = self.select_order[0]
                self.select_item()
            
            self.play_sound("move.wav")

    def click(self):
        if super().click():
            selected = self.selected_item.text()
            self.play_sound("click.wav")

    def select_item(self):

        text_glow_y = self.selected_item.geometry().y() - 43
        text_glow_width = self.selected_item.geometry().width() + 100

        self.parent_ui.set_current_selection(self.objectName(), self.selected_item.text())
        

        for i in self.Selectable.children():
            i.setStyleSheet("""
            color: rgb(56, 85, 112);
            font-size:22pt;
            """)
            

        self.text_glow.setGeometry(QtCore.QRect(-30, text_glow_y, text_glow_width, 141))
        self.selected_item.setStyleSheet("""
        color: rgb(209, 233, 255);
        font-size:22pt;
        """)

    def back(self):
        if super().back():
            self.parent_ui.tab_selector(0)
            self.play_sound("back.wav")

class Merchandise_ui(ui_frame,QtWidgets.QWidget,Merchandise_ui_form):
    def __init__(self, parent_ui=None, parent=None, flags=QtCore.Qt.WindowFlags(), submenu = None):
        super().__init__(parent_ui, parent, flags)

        self.submenu = submenu

        

    def setupUi(self, Form):
        super().setupUi(Form)
        self.cwd = os.getcwd().replace("\\","/")
        self.tab_bg.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/Merchandise/base.png"))
        self.text_glow.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/text_glow.png"))
        self.subframe = False
        self.select_frame = None

        if self.submenu == None:
            self.normal_select()
        elif self.submenu == "skateboard":
            self.skateboard_select()
        elif self.submenu == "accessories":
            self.accessories_select()

        self.select_frame.setGeometry(QtCore.QRect(0, 0, 458, 771))

        self.events()
    
    def normal_select(self):
        self.select_frame = self.Selectable

        self.title_bar.setText("Merchandise")

        self.setObjectName("merchandise_ui")
        self.selected_item = None
        prev_selected = self.parent_ui.get_current_selection(self.objectName())

        for selectable_label in self.select_frame.children():
            selectable_label:QtWidgets.QLabel
            if prev_selected == selectable_label.text():
                self.selected_item = selectable_label

        if self.selected_item == None:
            self.selected_item:QtWidgets.QLabel = self.Hats
        
        self.select_item()

        self.select_order = [
        self.Hats,
        self.TShirts,
        self.ButtonShirt,
        self.Hoodies,
        self.Jackets,
        self.Sweaters,
        self.Pants,
        self.Shoes,
        self.Socks,
        self.Accessories,
        self.Skateboards,
        ]

    def skateboard_select(self):
        self.select_frame = self.Selectable_Skateboards

        self.title_bar.setText("Skateboards")

        self.setObjectName("merchandise_ui_skateboard")
        self.selected_item = None
        prev_selected = self.parent_ui.get_current_selection(self.objectName())

        for selectable_label in self.select_frame.children():
            selectable_label:QtWidgets.QLabel
            if prev_selected == selectable_label.text():
                self.selected_item = selectable_label

        if self.selected_item == None:
            self.selected_item:QtWidgets.QLabel = self.Decks
        
        self.select_item()

        self.select_order = [
        self.Decks,
        self.Trucks,
        self.Wheels,
        ]
    
    def accessories_select(self):
        self.select_frame = self.Selectable_Accessories

        self.title_bar.setText("Accessories")

        self.setObjectName("merchandise_ui_accessories")
        self.selected_item = None
        prev_selected = self.parent_ui.get_current_selection(self.objectName())

        for selectable_label in self.select_frame.children():
            selectable_label:QtWidgets.QLabel
            if prev_selected == selectable_label.text():
                self.selected_item = selectable_label

        if self.selected_item == None:
            self.selected_item:QtWidgets.QLabel = self.Glasses
        
        self.select_item()

        self.select_order = [
        self.Glasses,
        self.Wrist,
        self.Necklaces,
        self.Rings,
        ]


    def events(self):
        pass

    def up(self):
        if super().up():
            
            index = self.select_order.index(self.selected_item)
            try:
                self.selected_item = self.select_order[index-1]
                self.select_item()
            except:
                self.selected_item = self.select_order[-1]
                self.select_item()

            self.play_sound("move.wav")
          
    def down(self):
        if super().down():
            
            index = self.select_order.index(self.selected_item)
            try:
                self.selected_item = self.select_order[index+1]
                self.select_item()
            except:
                self.selected_item = self.select_order[0]
                self.select_item()
            
            self.play_sound("move.wav")

    def click(self):
        if super().click():
            selected = self.selected_item.text()
            self.play_sound("click.wav")
            if selected in ["Accessories", "Skateboards"]:
                if selected == "Accessories":
                    self.parent_ui.tab_selector(5)
                elif selected == "Skateboards":
                    self.parent_ui.tab_selector(6)
            else:
                self.parent_ui.tab_selector(4, type = selected)
                self.parent_ui.editor_cont.setTitle(selected)
                self.parent_ui.editor_cont.setup_thumbs(selected)

    def select_item(self):

        text_glow_y = self.selected_item.geometry().y() - 43
        text_glow_width = self.selected_item.geometry().width() + 100

        self.parent_ui.set_current_selection(self.objectName(), self.selected_item.text())

        for i in self.select_frame.children():
            i.setStyleSheet("""
            color: rgb(56, 85, 112);
            font-size:22pt;
            """)
            

        self.text_glow.setGeometry(QtCore.QRect(-30, text_glow_y, text_glow_width, 141))
        self.selected_item.setStyleSheet("""
        color: rgb(209, 233, 255);
        font-size:22pt;
        """)

    def back(self):
        if super().back():
            if self.submenu == None:
                self.parent_ui.tab_selector(0)
            else:
                self.parent_ui.tab_selector(2)
            self.play_sound("back.wav")

class EditStyle_ui(ui_frame,QtWidgets.QWidget,EditStyle_ui_form):
    def setupUi(self, Form):
        super().setupUi(Form)
        self.cwd = os.getcwd().replace("\\","/")
        self.tab_bg.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/EditStyle/base.png"))
        self.text_glow.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/text_glow.png"))

        for i in self.editor_cont.children():

            if "_arrow_cover" in i.objectName():
                i.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/EditStyle/dpad_cover.png"))


        self.select_order = [
            self.Gesture1,
            self.Gesture2,
            self.Gesture3,
            self.Gesture4,
            self.Stance,
            self.Style,
            self.Posture,
        ]

        self.Stance_list = [
            "Goofy",
            "Regular"
        ]

        self.Style_list = [
            	"Standard",
	            "Loose",
	            "OG",
	            "Aggressive",
        ]

        self.Posture_list = [
            "Default",
	        "Straight",
	        "Hunched",
	        "Macho",
        ]

        self.gesture_order = [
            "High Pump",
            "Low Pump",
            "Prewind",
            "Peace",
            "Fingerpoint",
            "Raise The Roof",
            "Shaka",
            "Shrug",
            "Sky",
            "Snap!",
            "Soul Arch",
            "Nerd Alert",
            "Surfs's Up",
            "Swing High",
            "Swing Low",
            "Throw Arms",
            "Thumbs Down",
            "Wings",
            "Yard Sale",
            "Air Guitar",
            "Airplane",
            "Boxing",
            "Bruce",
            "Got the Time",
            "Horns",
            "Double Guns",
            "Dunno",
            "Finger Wag",
            "Fists",
            "Flex",
            "Flip Table",
            "Aaayyy!",
            "Freedom",
            "Why I Oughta",
            "Get Away!",
            "Get Outta Here",
            "Handcuffs",
        ]

        self.selected_item = None
        prev_selected = self.parent_ui.get_current_selection(self.objectName())

        for selectable_label in self.Selectable.children():
            selectable_label:QtWidgets.QLabel
            if prev_selected == selectable_label.text():
                self.selected_item = selectable_label

        if self.selected_item == None:
            self.selected_item:QtWidgets.QLabel = self.Gesture1
        
        self.select_item()

        for i in self.editor_cont.children():
            i:QtWidgets.QFrame
            if "_arrows" in i.objectName():
                left:QtWidgets.QLabel = i.children()[0]
                right:QtWidgets.QLabel = i.children()[1]

                left.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/arrow left.png"))
                right.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/arrow right.png"))

        self.Selectable:QtWidgets.QLabel = self.Selectable
        for child in self.Selectable.findChildren(QtWidgets.QWidget):
            font = child.font()
            font.setLetterSpacing(QtGui.QFont.PercentageSpacing, 93)
            child.setFont(font)

        self.events()
    
    def events(self):
        pass

    def up(self):
        if super().up():
            
            index = self.select_order.index(self.selected_item)
            try:
                self.selected_item = self.select_order[index-1]
                self.select_item()
            except:
                self.selected_item = self.select_order[-1]
                self.select_item()

            self.play_sound("move.wav")
          
    def down(self):
        if super().down():
            
            index = self.select_order.index(self.selected_item)
            try:
                self.selected_item = self.select_order[index+1]
                self.select_item()
            except Exception as e:
                print(e)
                self.selected_item = self.select_order[0]
                self.select_item()
            
            self.play_sound("move.wav")

    def left(self):
        if super().right():
            self.play_sound("down progress.wav")

            if "Gesture" in self.selected_item.objectName():
                current_val = self.selected_item.text()
                index = self.gesture_order.index(current_val)
                try:
                    self.selected_item.setText(self.gesture_order[index-1])
                except:
                    self.selected_item.setText(self.gesture_order[0])

                geo = self.selected_item.geometry()
                h = geo.height()
                self.selected_item.adjustSize()
                geo = self.selected_item.geometry()
                geo.setHeight(h)
                self.selected_item.setGeometry(geo)

                selected_text = self.selected_item.objectName()
                arrow_cont:QtWidgets.QFrame = getattr(self, f"{selected_text}_arrows")
                right_arrow = arrow_cont.children()[1]
                label_geo = self.selected_item.geometry()
                arrow_geo = right_arrow.geometry()
                arrow_geo.moveLeft(label_geo.right()-25)
                right_arrow.setGeometry(arrow_geo)

                text_glow_width = self.selected_item.geometry().width() + 70
                text_glow_y = self.selected_item.geometry().y() - 43
                self.text_glow.setGeometry(QtCore.QRect(50, text_glow_y, text_glow_width, 141))
            else:
                current_selection = self.selected_item.objectName()
                if current_selection == "Stance":
                    self.Stance_Settings:QtWidgets.QLabel
                    index = self.Stance_list.index(self.Stance_Settings.text())
                    self.Stance_Settings.setText( self.Stance_list[ not (index == 1) ] )
                
                elif current_selection == "Style":
                    self.Style_Settings:QtWidgets.QLabel
                    index = self.Style_list.index(self.Style_Settings.text())
                    self.Style_Settings.setText( self.Style_list[index-1] )
                
                
                elif current_selection == "Posture":
                    self.Posture_Settings:QtWidgets.QLabel
                    index = self.Posture_list.index(self.Posture_Settings.text())
                    
                    self.Posture_Settings.setText( self.Posture_list[index-1] )
                    
                settings:QtWidgets.QLabel = getattr(self, f"{current_selection}_Settings")
                geo = settings.geometry()
                h = geo.height()
                settings.adjustSize()
                geo = settings.geometry()
                geo.setHeight(h)
                settings.setGeometry(geo)

                selected_text = self.selected_item.objectName()
                arrow_cont:QtWidgets.QFrame = getattr(self, f"{selected_text}_arrows")
                right_arrow = arrow_cont.children()[1]
                label_geo = settings.geometry()
                arrow_geo = right_arrow.geometry()
                arrow_geo.moveLeft(label_geo.right()-25)
                right_arrow.setGeometry(arrow_geo)

    def right(self):
        if super().right():
            self.play_sound("up progress.wav")

            if "Gesture" in self.selected_item.objectName():
                current_val = self.selected_item.text()
                index = self.gesture_order.index(current_val)
                try:
                    self.selected_item.setText(self.gesture_order[index+1])
                except:
                    self.selected_item.setText(self.gesture_order[0])

                geo = self.selected_item.geometry()
                h = geo.height()
                self.selected_item.adjustSize()
                geo = self.selected_item.geometry()
                geo.setHeight(h)
                self.selected_item.setGeometry(geo)

                selected_text = self.selected_item.objectName()
                arrow_cont:QtWidgets.QFrame = getattr(self, f"{selected_text}_arrows")
                right_arrow = arrow_cont.children()[1]
                label_geo = self.selected_item.geometry()
                arrow_geo = right_arrow.geometry()
                arrow_geo.moveLeft(label_geo.right()-25)
                right_arrow.setGeometry(arrow_geo)

                text_glow_width = self.selected_item.geometry().width() + 70
                text_glow_y = self.selected_item.geometry().y() - 43
                self.text_glow.setGeometry(QtCore.QRect(50, text_glow_y, text_glow_width, 141))
            else:
                current_selection = self.selected_item.objectName()
                if current_selection == "Stance":
                    self.Stance_Settings:QtWidgets.QLabel
                    index = self.Stance_list.index(self.Stance_Settings.text())
                    self.Stance_Settings.setText( self.Stance_list[ not (index == 1) ] )
                
                elif current_selection == "Style":
                    self.Style_Settings:QtWidgets.QLabel
                    index = self.Style_list.index(self.Style_Settings.text())
                    try:
                        self.Style_Settings.setText( self.Style_list[index+1] )
                    except:
                        self.Style_Settings.setText( self.Style_list[0] )
                
                elif current_selection == "Posture":
                    self.Posture_Settings:QtWidgets.QLabel
                    index = self.Posture_list.index(self.Posture_Settings.text())
                    try:
                        self.Posture_Settings.setText( self.Posture_list[index+1] )
                    except:
                        self.Posture_Settings.setText( self.Posture_list[0] )
                    
                settings:QtWidgets.QLabel = getattr(self, f"{current_selection}_Settings")
                geo = settings.geometry()
                h = geo.height()
                settings.adjustSize()
                geo = settings.geometry()
                geo.setHeight(h)
                settings.setGeometry(geo)

                selected_text = self.selected_item.objectName()
                arrow_cont:QtWidgets.QFrame = getattr(self, f"{selected_text}_arrows")
                right_arrow = arrow_cont.children()[1]
                label_geo = settings.geometry()
                arrow_geo = right_arrow.geometry()
                arrow_geo.moveLeft(label_geo.right()-25)
                right_arrow.setGeometry(arrow_geo)

    def select_item(self):

        text_glow_y = self.selected_item.geometry().y() - 43
        text_glow_width = self.selected_item.geometry().width() + 50

        self.parent_ui.set_current_selection(self.objectName(), self.selected_item.text())

        for i in self.Selectable.children():
            i.setStyleSheet("""
            color: rgb(56, 85, 112);
            font-size:22pt;
            """)
        
        for i in self.editor_cont.children():
            i:QtWidgets.QLabel
            if "_Settings" in i.objectName():
                i.setStyleSheet("""
                color: rgb(14, 69, 111);
                font-size:18pt;
                """)
            
        for i in self.editor_cont.children():
            i:QtWidgets.QFrame
            if "_arrows" in i.objectName():
                current_geo = i.geometry()
                current_geo.setX(2000)
                i.setGeometry(current_geo)

            if "_arrow_cover" in i.objectName():
                i.setVisible(True)
                

        self.text_glow.setGeometry(QtCore.QRect(50, text_glow_y, text_glow_width, 141))
        self.selected_item.setStyleSheet("""
        color: rgb(209, 233, 255);
        font-size:22pt;
        """)

        if "Gesture" in self.selected_item.objectName():
            gesture_index = self.selected_item.objectName()
            arrow_selection:QtWidgets.QFrame = getattr(self,f"{gesture_index}_arrows")
            current_geo = arrow_selection.geometry()
            current_geo.setX(-7)
            arrow_selection.setGeometry(current_geo)

            arrow_cover:QtWidgets.QLabel = getattr(self, f"{gesture_index}_arrow_cover")
            arrow_cover.setVisible(False)
        
        else:
            personal_dets_index = self.selected_item.objectName()
            arrow_selection:QtWidgets.QFrame = getattr(self,f"{personal_dets_index}_arrows")
            current_geo = arrow_selection.geometry()
            current_geo.setX(-1)
            arrow_selection.setGeometry(current_geo)

            setting:QtWidgets.QLabel = getattr(self, f"{personal_dets_index}_Settings")
            setting.setStyleSheet("""
            color: #2a9cf4;
            font-size:18pt;
            """)

    

    def back(self):
        if super().back():
            self.parent_ui.tab_selector(0)
            self.play_sound("back.wav")
   
class selectItem_ui(ui_frame,QtWidgets.QWidget,selectItem_ui_form):
    def __init__(self, parent_ui=None, parent=None, flags=QtCore.Qt.WindowFlags(), type = None):
        super().__init__(parent_ui, parent, flags)

        self.menu_type = type

    def setupUi(self, Form):
        super().setupUi(Form)
        self.cwd = os.getcwd().replace("\\","/")

        self.selected = None

        self.tab_bg.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/SelectItem/base.png"))
        for attr in dir(self):
            if "Shadow" in attr:
                shadow:QtWidgets.QLabel = getattr(self,attr)
                shadow.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/SelectItem/box shadow.png"))
            elif "item_frame" in attr:
                frame_edge:QtWidgets.QLabel = getattr(self,attr)
                frame_edge.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/SelectItem/edges.png"))
                frame_edge.raise_()
                frame_edge.setVisible(False)
            elif "item__" in attr:
                frame: QtWidgets.QFrame = getattr(self, attr)

                # Add data attributes dynamically
                frame.thumbnail = ""
                frame.ingame_name = ""
                frame.gender = ""
                frame.section = ""
                frame.mat_id = ""

                # Add a function dynamically
                def parse_data(self, data):
                    self.thumbnail = data[5]
                    self.ingame_name = data[2]
                    self.gender = data[3]
                    self.section = data[4]
                    self.mat_id = data[1]

                import types
                frame.parse_data = types.MethodType(parse_data, frame)


        self.title_bar:QtWidgets.QLabel = self.title_bar

        y, x = self.parent_ui.get_selection_index(self.title_bar.text())
        selected_item:QtWidgets.QLabel = getattr(self, f"item__{x}_{y}")

        self.current_level = 0
        self.shift_value = 0
        self.unselectable = []


        self.section_rules = {
        "Jewellery":{"folder":"jewellery", "reset_enabled":True},
        "Jackets":{"folder":"outertorso", "reset_enabled":True},
        "Sweaters":{"folder":"outertorso", "reset_enabled":True},
        "Tshirt":{"folder":"outertorso", "reset_enabled":True},
        "Hoodies":{"folder":"outertorso", "reset_enabled":True},
        "Button Shirt":{"folder":"outertorso", "reset_enabled":True},
        "WristItem":{"folder":"wristitem", "reset_enabled":True},
        "Glasses":{"folder":"glasses", "reset_enabled":True},
        "Hat":{"folder":"hat", "reset_enabled":True},
        "Socks":{"folder":"sock", "reset_enabled":True},
        "Pants":{"folder":"pants", "reset_enabled":True},
        "SkateWheel":{"folder":"skatewheel", "reset_enabled":True},
        "SkateTruck":{"folder":"skatetruck", "reset_enabled":True},
        "SkateBoard":{"folder":"skateboard", "reset_enabled":True},
        "Rings":{"folder":"accessory", "reset_enabled":True},
        "Feet":{"folder":"feet", "reset_enabled":True},
        }



        self.select_item(selected_item)

        self.current_display = []
        self.thumb_list = []

        self.submenu_mode = False
        self.max_load_count = 0

    def setup_thumbs(self, title = None, thumb_range:tuple = (0,3)):
        if title == None:
            title = self.title_bar.text()
        
        section_list = {
        "Necklaces":"Jewellery",
        "Jackets":"Jackets",
        "Sweaters":"Sweaters",
        "T-Shirts":"Tshirt",
        "Hoodies":"Hoodies",
        "Button Shirts":"Button Shirt",
        "Wrist":"WristItem",
        "Glasses":"Glasses",
        "Hats":"Hat",
        "Socks":"Socks",
        "Pants":"Pants",
        "Wheels":"SkateWheel",
        "Trucks":"SkateTruck",
        "Decks":"SkateBoard",
        "Rings":"Rings",
        "Shoes":"Feet",
        }


        thumb_list = self.thumb_list_builder(title)
        self.unselectable = []
        selected_range = thumb_list[thumb_range[0]:thumb_range[1]]
        for x in range(3):
            for y in range(3):
                frame:QtWidgets.QLabel = getattr(self, f"frameedge__{x}_{y}")
                try:
                    current = selected_range[x][y]
                    
                    
                    if current[5] == "RESET":
                        path = f"{self.cwd}/assets/SelectItem/remove_item.png"

                    else:
                        folder_convert = self.section_rules[current[4]]["folder"]

                        if current[3] == "unisex":
                            path = f"{self.cwd}/assets/thumbnails/{folder_convert}/{current[5]}"
                        else:
                            path = f"{self.cwd}/assets/thumbnails/{current[3].lower()}/{folder_convert}/{current[5].lower()}.png"

                    parent:selectable_item_frame = frame.parent()
                    parent.setVisible(True)
                    frame.setPixmap(QtGui.QPixmap(path))
                    frame.parent().parse_data(current)
                    frame.show()
                except IndexError:
                    parent:selectable_item_frame = frame.parent()
                    parent.setVisible(False)
                    parent.parse_data((27704, '', '', '', '', 'EMPTY'))
                    self.unselectable.append([x,y])
        
    def setTitle(self, title):
        self.title_bar:QtWidgets.QLabel
        self.title_bar.setText(title)

    def thumb_list_builder(self, title):
        section_list = {
        "Necklaces":"Jewellery",
        "Jackets":"Jackets",
        "Sweaters":"Sweaters",
        "T-Shirts":"Tshirt",
        "Hoodies":"Hoodies",
        "Button Shirts":"Button Shirt",
        "Wrist":"WristItem",
        "Glasses":"Glasses",
        "Hats":"Hat",
        "Socks":"Socks",
        "Pants":"Pants",
        "Wheels":"SkateWheel",
        "Trucks":"SkateTruck",
        "Decks":"SkateBoard",
        "Rings":"Rings",
        "Shoes":"Feet",
        }
        gender_neutral = [
        "Wheels",
        "Trucks",
        "Decks",
        ]


        gender = self.parent_ui.recipe.gender.name


        if gender == "MALE":
            gender = "Male"
        elif gender == "FEMALE":
            gender = "Female"

        if title in gender_neutral:
            gender = "unisex"

        self.c.execute(""" 
        SELECT *
        FROM ingame_name_data 
        WHERE section = ? AND gender = ?
        ORDER BY ingame ASC;
                       """,(section_list[title], gender))
        
        data = self.c.fetchall()

        final_data = []
    
        self.max_load_count = len(data) + 1
        
        current_block = []

        addition = -1
        if self.section_rules[section_list[title]]["reset_enabled"] == True and self.current_level == 0:
            current_block.append((27704, '', '', '', '', 'RESET'))
            addition = 0

        for block in data[(self.current_level*3)+addition:]:
            if len(current_block) != 3:
                current_block.append(block)
            elif len(current_block) == 3:
                final_data.append(current_block)
                current_block = []
                current_block.append(block)

        if current_block != final_data[-1]:
            final_data.append(current_block)

        return final_data

    def select_item(self,item:selectable_item_frame, update = False):
        if update == True:
            self.setup_thumbs()

        try:
            name = item.objectName()

            ingame = item.ingame_name
            self.name.setText(ingame)

            row, collumn = name.split("__")[1].split("_")

            row = int(row)
            collumn = int(collumn)

            while item.thumbnail == "EMPTY":
                collumn = collumn - 1
                item:selectable_item_frame = getattr(self, f"item__{row}_{collumn}")




            selected_item:QtWidgets.QLabel = getattr(self, f"item_frame__{row}_{collumn}")

            selected_item.setVisible(True)

            self.selected = item
        except Exception as e:

            print(e)
            #most likely the first init
            #print("weird probs the first load")
            pass
        
    def up(self):
        if super().up() == True:
            update = False
            name = self.selected.objectName()

            row, collumn = name.split("__")[1].split("_")
            row = int(row)
            collumn = int(collumn)

            prev_selected:QtWidgets.QLabel = getattr(self, f"item_frame__{row}_{collumn}")
            prev_selected.setVisible(False)
        

            if row != 0:
                row = row - 1
                self.shift_value = self.shift_value - 1
            else:
                if self.current_level != 0:
                    self.current_level = self.current_level - 1
                    self.shift_value = self.shift_value - 1
                    update = True

            selected_item:QtWidgets.QLabel = getattr(self, f"item__{row}_{collumn}")
            self.select_item(selected_item, update = update)

    def down(self):
        if super().down() == True:
            update = False
            name = self.selected.objectName()

            row, collumn = name.split("__")[1].split("_")
            row = int(row)
            collumn = int(collumn)

            current_pos = [row,collumn, self.shift_value, self.current_level]

            prev_selected:QtWidgets.QLabel = getattr(self, f"item_frame__{row}_{collumn}")
            prev_selected.setVisible(False)

            max_shift = (math.ceil(self.max_load_count/3))-1

            if row != 2:
                row = row +1
                self.shift_value = self.shift_value + 1
            else:
                if self.shift_value < max_shift:
                    self.current_level = self.current_level + 1
                    self.shift_value = self.shift_value + 1
                    update = True


            if [row,collumn] in self.unselectable:
                row = current_pos[0]
                collumn = current_pos[1]
                self.shift_value = current_pos[2]

            selected_item:QtWidgets.QLabel = getattr(self, f"item__{row}_{collumn}")


            self.select_item(selected_item, update = update)
    
    def left(self):
        if super().left() == True:
            update = False
            name = self.selected.objectName()

            row, collumn = name.split("__")[1].split("_")
            row = int(row)
            collumn = int(collumn)

            prev_selected:QtWidgets.QLabel = getattr(self, f"item_frame__{row}_{collumn}")
            prev_selected.setVisible(False)
        

            if collumn == 0 and row != 0:
                collumn = 2
                row = row - 1
                self.shift_value = self.shift_value - 1
            elif collumn == 0 and row == 0:
                if self.current_level == 0:
                    collumn = 0
                else:
                    collumn = 2
                    self.current_level = self.current_level-1
                    self.shift_value = self.shift_value - 1
                    update = True
                    
            else:
                collumn = collumn - 1

            selected_item:QtWidgets.QLabel = getattr(self, f"item__{row}_{collumn}")


            self.select_item(selected_item, update = update)
    
    def right(self):
        if super().right() == True:
            update = False

            name = self.selected.objectName()

            row, collumn = name.split("__")[1].split("_")
            row = int(row)
            collumn = int(collumn)

            current_pos = [row,collumn]

            prev_selected:QtWidgets.QLabel = getattr(self, f"item_frame__{row}_{collumn}")
            prev_selected.setVisible(False)

            max_shift = (math.ceil(self.max_load_count/3))-1

            if collumn == 2 and row != 2:
                collumn = 0
                row = row+1
                self.shift_value = self.shift_value + 1
            elif collumn == 2 and row == 2:
                if self.shift_value < max_shift:
                    collumn = 0
                    self.current_level = self.current_level + 1
                    self.shift_value = self.shift_value + 1
                    update = True
            else:
                collumn = collumn+1
            
            if [row,collumn] in self.unselectable:
                row = current_pos[0]
                collumn = current_pos[1]

            selected_item:QtWidgets.QLabel = getattr(self, f"item__{row}_{collumn}")


            self.select_item(selected_item, update=update)
    
    def click(self):
        if super().click() == True:
            pass

    def back(self):
        
        submenu_skateboard = [
            "Decks",
            "Trucks",
            "Wheels",]
        
        submenu_accessories = [
            "Glasses",
            "Wrist",
            "Necklaces",
            "Rings",
        ]

        if super().back() == True:
            if self.title_bar.text() in submenu_skateboard:
                self.parent_ui.tab_selector(6)
            elif self.title_bar.text() in submenu_accessories:
                self.parent_ui.tab_selector(5)
            else:
                self.parent_ui.tab_selector(2)
            self.play_sound("back.wav")

    def reset(self):
        if super().reset() == True:
            pass


#main ui
class main_ui(QtWidgets.QWidget,main_ui_form):
    def setupUi(self, Form):
        super().setupUi(Form)
        windowmanager.title_bar_handler(Form,self.titlebar,self.close_but,self.mini_but)

        self.recipe:Recipe = Recipe()

        self.cwd = os.getcwd().replace("\\","/")
        self.bg:QtWidgets.QLabel = self.bg
        self.current_items = {}


        self.Model_window = QtModelWidget(self.Model_frame)
        self.Model_window.set_background_image(f"{self.cwd}/assets/render backdrop.png")

        #self.Model_window.add_shadow_catcher(size=100, y=0)

        self.Model_window.start_turntable_spin(0)

        layout = QtWidgets.QVBoxLayout(self.Model_frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.Model_window)

        self.test_load_models()

        self.Model_window.set_camera_by_direction(
                                    x = 0,
                                    y = 0,
                                    z = 2,
                                    )

        self.tab_selector(0)

        self.spin_map_range = (0,4.6)

        self.selected_data = {
        "Hats":[0,0],
        "T-Shirts":[0,0],
        "Button Shirt":[0,0],
        "Hoodies":[0,0],
        "Jackets":[0,0],
        "Sweaters":[0,0],
        "Pants":[0,0],
        "Shoes":[0,0],
        "Socks":[0,0],
        "Glasses":[0,0],
        "Wrist":[0,0],
        "Necklaces":[0,0],
        "Rings":[0,0],
        "Docks":[0,0],
        "Trucks":[0,0],
        "Wheels":[0,0],
        }

        self.controller_thread = ControllerThread()
        self.controller_thread.start()
        self.controller_thread.changed_state.connect(self.controller_change)

        #do string detection instead on object as im reinstancing the class

        self.controller_inputs = {}

        self.bg.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/bg.png"))
        self.events()
    
    def events(self):
        pass
    
    def tab_selector(self, tab_index,type = None):

        tabs = [
            base_ui(parent_ui=self),
            bodyMods_ui(parent_ui=self),
            Merchandise_ui(parent_ui=self),
            EditStyle_ui(parent_ui=self),
            selectItem_ui(parent_ui=self, type=type),
            Merchandise_ui(parent_ui=self, submenu="accessories"),
            Merchandise_ui(parent_ui=self, submenu="skateboard"),
        ]
        tab = tabs[tab_index]
        tab.setupUi(tab)
        tab.setParent(self.editor_cont.parent())
        tab.setGeometry(self.editor_cont.geometry())
        tab.show()
        self.editor_cont:ui_frame = tab

    def set_current_selection(self, key, item):
        self.current_items[key] = item

    def get_current_selection(self, key):
        try:
            return self.current_items[key]
        except KeyError:
            return None

    def load_model(self, model_path):

        if os.path.exists(model_path):
            model = QtModel()
            model.load_gltf(model_path)
            self.Model_window.add_model(model)
            self.Model_window.update()
        else:
            print(f"path does not exist:\n{model_path}")

    def test_load_models(self):
        model_test_list = [
            "model (1).glb",
            "model (2).glb",
            "model (3).glb",
            "model (4).glb",
            "model (5).glb",
            "model (6).glb",
        ]

        for model in model_test_list:
            self.load_model(f"{self.cwd}/assets/models/testing/{model}")

    
    def spin_character(self, left, right):
        mapped_val_left = np.interp(left, (0, 255), self.spin_map_range)
        mapped_val_right = -1*(np.interp(right, (0, 255), self.spin_map_range))
        self.Model_window._spin_speed = (mapped_val_left + mapped_val_right)

    

    def controller_change(self,controller_data):


        up_down = abs(controller_data["stick_values"]["left_stick"][1]) > abs(controller_data["stick_values"]["left_stick"][0])
        left_right = abs(controller_data["stick_values"]["left_stick"][0]) > abs(controller_data["stick_values"]["left_stick"][1])


        try:
            #left stick
            if controller_data["stick_values"]["left_stick"][1] <= -16384 and controller_data["stick_values"]["left_stick"][1] < 0 and up_down:
                self.editor_cont.down_signal.emit()

            elif controller_data["stick_values"]["left_stick"][1] >= -16384 and controller_data["stick_values"]["left_stick"][1] > 0 and up_down:
                self.editor_cont.up_signal.emit()

            elif controller_data["stick_values"]["left_stick"][0] <= -16384 and controller_data["stick_values"]["left_stick"][0] < 0 and left_right:
                self.editor_cont.left_signal.emit()

            elif controller_data["stick_values"]["left_stick"][0] >= -16384 and controller_data["stick_values"]["left_stick"][0] > 0 and left_right:
                self.editor_cont.right_signal.emit()

            if controller_data["stick_values"]["left_trigger"] >= 30 or controller_data["stick_values"]["right_trigger"] >= 30:
                self.spin_character(controller_data["stick_values"]["left_trigger"], controller_data["stick_values"]["right_trigger"])

            if controller_data["stick_values"]["right_trigger"] <= 30 and controller_data["stick_values"]["left_trigger"] <= 30:
                self.Model_window._spin_speed = 0                

            #dpad
            if controller_data["buttons"]["DPAD_UP"]:
                self.editor_cont.up_signal.emit()
            elif controller_data["buttons"]["DPAD_DOWN"]:
                self.editor_cont.down_signal.emit()
            elif controller_data["buttons"]["DPAD_LEFT"]:
                self.editor_cont.left_signal.emit()
            elif controller_data["buttons"]["DPAD_RIGHT"]:
                self.editor_cont.right_signal.emit()

            #buttons
            elif controller_data["buttons"]["A"]:
                self.editor_cont.click_signal.emit()
            elif controller_data["buttons"]["B"]:
                self.editor_cont.back_signal.emit()
            elif controller_data["buttons"]["X"]:
                self.editor_cont.toggle_clothing_signal.emit()
            elif controller_data["buttons"]["Y"]:
                self.editor_cont.reset_signal.emit()
            




        except KeyError:
            print("skipped as controller not initialized")

        self.controller_inputs = controller_data


    def get_selection_index(self,name):
        return self.selected_data[name]

    def set_selection_index(self, name, value):
        self.selected_data[name] = value



if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    Form = QtWidgets.QWidget()
    ui = main_ui()
    ui.setupUi(Form)
    Form.show()
    sys.exit(app.exec_())

from mainui import Ui_Form as main_ui_form

from Uis.baseui import Ui_Form as base_ui_form
from Uis.bodyMods import Ui_Form as bodyMods_ui_form
from Uis.Merchandise import Ui_Form as Merchandise_ui_form
from Uis.EditStyle import Ui_Form as EditStyle_ui_form
from Uis.SelectItem import Ui_Form as selectItem_ui_form

from PyQt5 import QtCore, QtGui, QtWidgets, Qt
from controller_handler import ControllerThread
from QtTitleBarManager import windowmanager
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
import os
import time
import json
import sqlite3
from S3RecipeHandler.Recipe import Recipe

with open("settings.json","r") as file:
    settings = json.loads(file.read())
    file.close()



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
            print(selected)
            self.play_sound("click.wav")

            if selected == "Body Mods":
                self.parent_ui.tab_selector(1)
            elif selected == "Merchandise":
                self.parent_ui.tab_selector(2)
            elif selected == "Edit Style":
                self.parent_ui.tab_selector(3)

    def select_item(self):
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

        self.select_order = [
        self.Gender,
        self.Skin,
        self.Hair,
        self.BodyShape,
        self.FacialMods,
        self.UpperTattoo,
        self.LowerTattoo,
        ]
        self.selected_item:QtWidgets.QLabel = self.BodyShape
        self.select_item()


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
            print(selected)
            self.play_sound("click.wav")

    def select_item(self):

        text_glow_y = self.selected_item.geometry().y() - 43
        text_glow_width = self.selected_item.geometry().width() + 100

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
    def setupUi(self, Form):
        super().setupUi(Form)
        self.cwd = os.getcwd().replace("\\","/")
        self.tab_bg.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/Merchandise/base.png"))
        self.text_glow.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/text_glow.png"))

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
        self.selected_item:QtWidgets.QLabel = self.Hats
        self.select_item()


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
            print(selected)
            self.play_sound("click.wav")
            self.parent_ui.tab_selector(4, type = selected)

    def select_item(self):

        text_glow_y = self.selected_item.geometry().y() - 43
        text_glow_width = self.selected_item.geometry().width() + 100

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

    def thumb_list_builder(self,section):
        gender = self.parent_ui.recipe.gender.value
        print(gender)
        self.c.execute(""" 
        SELECT thumbnail 
        FROM ingame_name_data 
        WHERE section = ? AND gender = ?;
                       """,(section, gender))

    def tab_selector(self, type):
        possible_types = {
            "Hats": "Hat",
            "TShirts": "Tshirt",
            "ButtonShirt": "Button Shirt",
            "Hoodies": "Hoodies",
            "Jackets": "Jackets",
            "Sweaters": "Sweaters",
            "Pants": "Pants",
            "Shoes": "Feet",
            "Socks": "Socks",
            "Accessories": "ACCESSORIES_ext",
            "Skateboards": "SKATEBOARDS_ext",
        }
        
        

        if type in possible_types.keys:
            if "_ext" in possible_types[type]:
                if type == "Accessories":
                    pass
                elif type == "Skateboards":
                    pass
            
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
        self.tab_bg.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/SelectItem/base.png"))
        for attr in dir(self):
            if "Shadow" in attr:
                shadow:QtWidgets.QLabel = getattr(self,attr)
                shadow.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/SelectItem/box shadow.png"))
            elif "frameedge" in attr:
                frame_edge:QtWidgets.QLabel = getattr(self,attr)
                frame_edge.setPixmap(QtGui.QPixmap(f"{self.cwd}/assets/SelectItem/edges.png"))


    def up(self):
        if super().up() == True:
            pass
    
    def down(self):
        if super().down() == True:
            pass
    
    def left(self):
        if super().left() == True:
            pass
    
    def right(self):
        if super().right() == True:
            pass
    
    def click(self):
        if super().click() == True:
            pass

    def back(self):
        if super().back() == True:
            pass

    def reset(self):
        if super().reset() == True:
            pass

class main_ui(QtWidgets.QWidget,main_ui_form):
    def setupUi(self, Form):
        super().setupUi(Form)
        windowmanager.title_bar_handler(Form,self.titlebar,self.close_but,self.mini_but)

        self.recipe:Recipe = Recipe()

        self.cwd = os.getcwd().replace("\\","/")
        self.bg:QtWidgets.QLabel = self.bg

        self.tab_selector(0)

        self.controller_thread = ControllerThread()
        self.controller_thread.start()
        self.controller_thread.changed_state.connect(self.controller_change)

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
            selectItem_ui(parent_ui=self, type=type)
            ]
        tab = tabs[tab_index]
        tab.setupUi(tab)
        tab.setParent(self.editor_cont.parent())  
        tab.setGeometry(self.editor_cont.geometry())  
        tab.show()

        # replace reference
        self.editor_cont:ui_frame = tab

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




if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    Form = QtWidgets.QWidget()
    ui = main_ui()
    ui.setupUi(Form)
    Form.show()
    sys.exit(app.exec_())

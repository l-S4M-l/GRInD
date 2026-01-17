import sys
from PyQt5 import QtWidgets, QtCore
from mesh_manager import QtModel, QtModelWidget
import numpy as np

class MainWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QtModel System")

        self.qtmodelwidget = QtModelWidget()

        self.qtmodelwidget.set_background_image(r"C:\Users\manni\Downloads\image.png")
        btn_load = QtWidgets.QPushButton("Load Model")
        btn_load.clicked.connect(self.load_model)

        btn_cam = QtWidgets.QPushButton("Move Camera")
        btn_cam.clicked.connect(self.move_camera)

        label = QtWidgets.QLabel()
        label.setText("morph postition")

        self.btn_slider = QtWidgets.QSlider()
        self.btn_slider.setOrientation(QtCore.Qt.Orientation.Horizontal)
        self.btn_slider.setMaximum(100)
        self.btn_slider.valueChanged.connect(self.morph_animation)

        btn_texture = QtWidgets.QPushButton("load texture")
        btn_texture.clicked.connect(self.load_texture)

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(self.qtmodelwidget)
        layout.addWidget(btn_load)
        layout.addWidget(btn_cam)
        layout.addWidget(label)
        layout.addWidget(self.btn_slider)
        layout.addWidget(btn_texture)
        self.setLayout(layout)

    def load_model(self):
        model = QtModel()
        model.load_gltf("model.glb")
        self.qtmodelwidget.add_model(model)
        self.qtmodelwidget.update()

        mesh = self.qtmodelwidget.model_list[0].mesh

    def morph_animation(self):
        max = self.btn_slider.maximum()
        min = self.btn_slider.minimum()

        index = self.btn_slider.value()

        morph_range = np.linspace(0.0, 1.0, (max-min)+1)

        mesh:QtModel = self.qtmodelwidget.model_list[0]


        mesh.apply_morph(morph_range[index])
        QtWidgets.QApplication.processEvents()

    def load_texture(self):
        model = self.qtmodelwidget.model_list[0]

        model.textures["diffuse"] = r"C:\Users\manni\Downloads\preview.png"

        # Remove & re-add actor (VTK-safe way)
        self.qtmodelwidget.remove_model(model)
        self.qtmodelwidget.add_model(model)

        self.qtmodelwidget.update()
        

    def move_camera(self):
        self.qtmodelwidget.set_camera(x=5, y=5, z=5)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = MainWindow()
    win.resize(1000, 800)
    win.show()
    sys.exit(app.exec_())

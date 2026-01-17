import os
import base64
import numpy as np
import pyvista as pv
from pyvistaqt import QtInteractor
from PyQt5 import QtWidgets, QtCore
from pygltflib import GLTF2
import math


class QtModel:
    def __init__(self):
        self.mesh:pv.PolyData = None
        self.base_vertices = None
        self.base_points = None
        self.faces = None
        self.morph_targets = []
        self.textures = {}          # {"diffuse": path, "normal": path, ...}
        self._actor = None          # set by QtModelWidget when added
        self.filepath = None

    # ----------------------------------------------------------------------
    # Public API
    # ----------------------------------------------------------------------
    def load_gltf(self, path: str):
        """Load a glTF/GLB model and set vertices, faces, morph targets and UVs."""
        self.filepath = path
        gltf = GLTF2().load(path)

        mesh = gltf.meshes[0]
        prim = mesh.primitives[0]

        # --- Vertices ---
        self.base_vertices = self._read_accessor(gltf, prim.attributes.POSITION)

        # --- Faces ---
        index_data = self._read_accessor(gltf, prim.indices)
        index_data = index_data.astype(np.int64).flatten()
        triangle_count = len(index_data) // 3
        triangles = index_data.reshape(triangle_count, 3)
        num_vertices_column = np.full((triangle_count, 1), 3, dtype=index_data.dtype)
        faces_with_counts = np.hstack([num_vertices_column, triangles])
        self.faces = faces_with_counts.flatten()

        # Create PyVista mesh
        self.mesh = pv.PolyData(self.base_vertices, self.faces)

        self.base_points = self.mesh.points.copy()

        # --- UVs ---
        if hasattr(prim.attributes, "TEXCOORD_0") and prim.attributes.TEXCOORD_0 is not None:
            uvs = self._read_accessor(gltf, prim.attributes.TEXCOORD_0)
            if uvs is not None and len(uvs) == len(self.base_vertices):
                self._apply_uvs(uvs)

        # --- Morph targets ---
        self.morph_targets.clear()
        if prim.targets:
            for target in prim.targets:
                morph_index = target["POSITION"]
                morph_array = self._read_accessor(gltf, morph_index, self.base_vertices.shape)
                self.morph_targets.append(morph_array)

    def set_texture(self, path: str, type: str = "diffuse"):
        """Store texture path and apply immediately if actor exists."""
        self.textures[type] = path
        if self._actor is not None and type == "diffuse":
            tex = self._make_texture_from_path(path)
            if tex is not None:
                self._actor.texture = tex

    def apply_morph(self, t: float, morph_index: int = 0):
        """Apply a shape key interpolation (0–1)."""
        if not self.morph_targets or self.mesh is None:
            return
        t = float(max(0.0, min(1.0, t)))
        target = self.morph_targets[morph_index]
        new_positions = self.base_vertices + (target * t)
        self.mesh.points = new_positions

    def get_diffuse_texture(self):
        """Return a PyVista texture object for diffuse map, if any."""
        path = self.textures.get("diffuse")
        if not path:
            return None
        return self._make_texture_from_path(path)


    # ----------------------------------------------------------------------
    # Internals
    # ----------------------------------------------------------------------
    def _make_texture_from_path(self, path: str):
        if not path or not os.path.exists(path):
            return None
        try:
            return pv.read_texture(path)
        except Exception:
            return None

    def _apply_uvs(self, uvs: np.ndarray):
        if uvs is None or self.mesh is None:
            return

        # Make writable float32 copy
        uvs = np.array(uvs, dtype=np.float32, copy=True)

        if uvs.ndim != 2 or uvs.shape[0] != self.mesh.n_points:
            return

        # glTF → VTK V-axis flip
        uvs[:, 1] = 1.0 - uvs[:, 1]

        # 🔑 THIS IS THE IMPORTANT PART (older PyVista)
        self.mesh.active_texture_coordinates = uvs
        
    def _read_accessor(self, gltf, accessor_index, base_shape=None):
        accessor = gltf.accessors[accessor_index]

        component_map = {
            5120: np.int8,
            5121: np.uint8,
            5122: np.int16,
            5123: np.uint16,
            5125: np.uint32,
            5126: np.float32,
        }

        type_map = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
        num_components = type_map[accessor.type]
        dtype = component_map[accessor.componentType]

        def _read_buffer_view(bv_index, offset, count, dtype, components):
            buffer_view = gltf.bufferViews[bv_index]
            buffer = gltf.buffers[buffer_view.buffer]

            if buffer.uri is None:
                blob = gltf.binary_blob()
            else:
                encoded = buffer.uri.split(",")[1]
                blob = base64.b64decode(encoded)

            start = (buffer_view.byteOffset or 0) + (offset or 0)
            stride = np.dtype(dtype).itemsize * components
            end = start + stride * count

            raw = blob[start:end]
            arr = np.frombuffer(raw, dtype=dtype)
            arr = arr.reshape((count, components))
            return arr

        if accessor.bufferView is not None:
            return _read_buffer_view(
                accessor.bufferView,
                accessor.byteOffset,
                accessor.count,
                dtype,
                num_components,
            )

        if accessor.sparse is not None:
            s = accessor.sparse
            count = accessor.count
            if base_shape is not None:
                out = np.zeros(base_shape, dtype=dtype)
            else:
                out = np.zeros((count, num_components), dtype=dtype)

            idx_dtype = component_map[s.indices.componentType]
            idx_arr = _read_buffer_view(
                s.indices.bufferView,
                s.indices.byteOffset,
                s.count,
                idx_dtype,
                1,
            ).flatten()

            val_arr = _read_buffer_view(
                s.values.bufferView,
                s.values.byteOffset,
                s.count,
                dtype,
                num_components,
            )

            valid = idx_arr < out.shape[0]
            out[idx_arr[valid]] = val_arr[valid]
            return out

        raise RuntimeError("Accessor has neither bufferView nor sparse data")


class QtModelWidget(QtWidgets.QWidget):
    def __init__(self, parent=None, interact = False):
        super().__init__(parent=parent)
        
        self.plotter = QtInteractor(self)
        self.plotter.renderer.SetBackground(0, 0, 0)
        self.plotter.interactor.setAttribute(QtCore.Qt.WA_NativeWindow, True)
        self.plotter.interactor.setAttribute(QtCore.Qt.WA_PaintOnScreen, True)

        iren = self.plotter.interactor

        if interact == False:
            iren.Disable()

        self.plotter.interactor.setStyleSheet("border: none; margin: 0px; padding: 0px;")

        self._spin_timer = QtCore.QTimer(self)
        self._spin_timer.timeout.connect(self._spin_step)
        self._spin_speed = 0.0

        self.model_list = []
        self.dirty = False
        self.background_image_path = None

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.plotter.interactor)
        self.setLayout(layout)
    
    def set_background_image(self, image_path: str):
        """Set a background image for the 3D viewport."""
        if not os.path.exists(image_path):
            print(f"Background image not found: {image_path}")
            return
        
        try:
            # Read the image using PyVista
            self.background_image_path = image_path
            
            # Add background image to the renderer
            self.plotter.add_background_image(image_path, scale=1.01, as_global=True)
            self.plotter.render()
            
        except Exception as e:
            print(f"Error setting background image: {e}")

    # ----------------------------------------------------------------------
    # Model management
    # ----------------------------------------------------------------------
    def add_model(self, qmodel: QtModel):
        # Debug: Check if texture coordinates exist
        if 'Texture Coordinates' in qmodel.mesh.point_data:
            print(f"✓ Texture coordinates found: {qmodel.mesh.point_data['Texture Coordinates'].shape}")
        else:
            print("✗ No texture coordinates found!")
            print(f"Available arrays: {list(qmodel.mesh.point_data.keys())}")
        
        tex = qmodel.get_diffuse_texture()

        actor = self.plotter.add_mesh(
            qmodel.mesh,
            texture=tex,
            smooth_shading=True,
            reset_camera=False,
            scalars=None
        )

        qmodel._actor = actor
        self.model_list.append(qmodel)

    def remove_model(self, qmodel: QtModel):
        if qmodel in self.model_list:
            self.model_list.remove(qmodel)
            if qmodel._actor is not None:
                self.plotter.remove_actor(qmodel._actor)
                qmodel._actor = None

    # ----------------------------------------------------------------------
    # Rendering
    # ----------------------------------------------------------------------
    def update(self):
        self.plotter.render()

    # ----------------------------------------------------------------------
    # Camera
    # ----------------------------------------------------------------------
    
    def start_turntable_spin(self, speed_deg_per_frame=0.5, fps=60):
        self._spin_speed = speed_deg_per_frame
        self._spin_timer.start(int(1000 / fps))

    def stop_turntable_spin(self):
        self._spin_timer.stop()

    def _spin_step(self):
        self.spin_camera_around_y(self._spin_speed)

    def spin_camera_around_y(self, delta_deg):
        """
        Turntable spin around world Y axis through the focal point.
        Does NOT change pitch or framing.
        """
        cam = self.plotter.camera

        focal = np.array(cam.focal_point)
        pos = np.array(cam.position)

        # Vector from focal → camera
        v = pos - focal

        # Rotation around world Y
        angle = math.radians(delta_deg)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        x = v[0] * cos_a + v[2] * sin_a
        z = -v[0] * sin_a + v[2] * cos_a

        new_pos = focal + np.array([x, v[1], z])

        cam.position = tuple(new_pos)
        cam.up = (0, 1, 0)  # lock up axis

        self.plotter.render()

    def set_camera_by_direction(self, x=None, y=None, z=None, 
                            dx=None, dy=None, dz=None,
                            ux=None, uy=None, uz=None,
                            distance=None):
        """
        Set camera using position and look direction (more intuitive).
        
        Args:
            x, y, z: Camera position
            dx, dy, dz: Look direction (will be normalized automatically)
            ux, uy, uz: Up vector
            distance: Distance from camera to focal point
        """
        import numpy as np
        cam = self.plotter.camera
        
        # Get current values
        current_pos = np.array(cam.position)
        current_focal = np.array(cam.focal_point)
        current_up = np.array(cam.up)
        current_distance = cam.distance
        
        # Update position
        if x is not None or y is not None or z is not None:
            new_pos = np.array([
                x if x is not None else current_pos[0],
                y if y is not None else current_pos[1],
                z if z is not None else current_pos[2]
            ])
            cam.position = tuple(new_pos)
            current_pos = new_pos
        
        # Update direction -> this changes focal point
        if dx is not None or dy is not None or dz is not None:
            # Get or use current direction
            current_dir = (current_focal - current_pos) / np.linalg.norm(current_focal - current_pos)
            
            new_dir = np.array([
                dx if dx is not None else current_dir[0],
                dy if dy is not None else current_dir[1],
                dz if dz is not None else current_dir[2]
            ])
            
            # Normalize direction
            new_dir = new_dir / np.linalg.norm(new_dir)
            
            # Update focal point based on direction and distance
            dist = distance if distance is not None else current_distance
            cam.focal_point = tuple(current_pos + new_dir * dist)
        
        # Update up vector
        if ux is not None or uy is not None or uz is not None:
            new_up = np.array([
                ux if ux is not None else current_up[0],
                uy if uy is not None else current_up[1],
                uz if uz is not None else current_up[2]
            ])
            cam.up = tuple(new_up)
        
        self.plotter.render()

    def get_camera_with_direction(self):
        """Get camera params including normalized direction."""
        import numpy as np
        cam = self.plotter.camera
        
        pos = np.array(cam.position)
        focal = np.array(cam.focal_point)
        direction = focal - pos
        direction_norm = direction / np.linalg.norm(direction)
        
        return {
            'position': tuple(pos),
            'direction': tuple(direction_norm),
            'up': cam.up,
            'focal_point': tuple(focal),
            'distance': cam.distance
        }

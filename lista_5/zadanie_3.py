import moderngl_window as mglw
import moderngl
import numpy as np
from pyrr import Matrix44, Vector3
import json
import os

def create_cylinder_vao(ctx, prog, radius=0.5, height=1.0, segments=20):
    vertices = []
    for i in range(segments):
        a1 = (i / segments) * 2 * np.pi
        a2 = ((i + 1) / segments) * 2 * np.pi
        
        n1 = [np.cos(a1), 0, np.sin(a1)]
        n2 = [np.cos(a2), 0, np.sin(a2)]
        
        # Ściana boczna (2 trójkąty)
        vertices.extend([np.cos(a1)*radius,  height/2, np.sin(a1)*radius, *n1])
        vertices.extend([np.cos(a1)*radius, -height/2, np.sin(a1)*radius, *n1])
        vertices.extend([np.cos(a2)*radius, -height/2, np.sin(a2)*radius, *n2])
        
        vertices.extend([np.cos(a1)*radius,  height/2, np.sin(a1)*radius, *n1])
        vertices.extend([np.cos(a2)*radius, -height/2, np.sin(a2)*radius, *n2])
        vertices.extend([np.cos(a2)*radius,  height/2, np.sin(a2)*radius, *n2])
        
        vertices.extend([0, height/2, 0,  0, 1, 0])
        vertices.extend([np.cos(a1)*radius, height/2, np.sin(a1)*radius, 0, 1, 0])
        vertices.extend([np.cos(a2)*radius, height/2, np.sin(a2)*radius, 0, 1, 0])
        
        vertices.extend([0, -height/2, 0,  0, -1, 0])
        vertices.extend([np.cos(a2)*radius, -height/2, np.sin(a2)*radius, 0, -1, 0])
        vertices.extend([np.cos(a1)*radius, -height/2, np.sin(a1)*radius, 0, -1, 0])

    vbo = ctx.buffer(np.array(vertices, dtype='f4'))
    return ctx.vertex_array(prog, [(vbo, '3f 3f', 'in_position', 'in_normal')])


class Zadanie3(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "Zadanie 3."
    window_size = (1024, 768)
    resizable = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.prog_obj = self.ctx.program(
            vertex_shader='''
                #version 330
                in vec3 in_position;
                in vec3 in_normal;
                uniform mat4 m_proj;
                uniform mat4 m_view;
                uniform mat4 m_model;
                out vec3 v_normal;
                void main() {
                    gl_Position = m_proj * m_view * m_model * vec4(in_position, 1.0);
                    v_normal = mat3(m_model) * in_normal; 
                }
            ''',
            fragment_shader='''
                #version 330
                in vec3 v_normal;
                uniform vec3 color;
                out vec4 f_color;
                void main() {
                    vec3 light_dir = normalize(vec3(0.8, 1.0, 0.5));
                    float lum = max(dot(normalize(v_normal), light_dir), 0.2);
                    f_color = vec4(color * lum, 1.0);
                }
            '''
        )

        self.prog_grid = self.ctx.program(
            vertex_shader='''
                #version 330
                in vec3 in_position;
                in vec3 in_normal;
                in vec2 in_texcoord_0;
                uniform mat4 m_proj;
                uniform mat4 m_view;
                uniform mat4 m_model;
                out vec3 v_pos;
                void main() {
                    vec4 pos = m_model * vec4(in_position, 1.0);
                    v_pos = pos.xyz;
                    gl_Position = m_proj * m_view * pos;
                }
            ''',
            fragment_shader='''
                #version 330
                in vec3 v_pos;
                out vec4 f_color;
                void main() {
                    vec2 grid = abs(fract(v_pos.xz) - 0.5);
                    float line = min(grid.x, grid.y);
                    if (line < 0.02) {
                        f_color = vec4(1.0, 1.0, 1.0, 0.4); // Jasne linie
                    } else {
                        f_color = vec4(0.1, 0.1, 0.1, 0.2); // Przezroczyste tło
                    }
                }
            '''
        )

        self.geometries = {
            "cube": mglw.geometry.cube(size=(1.0, 1.0, 1.0)),
            "sphere": mglw.geometry.sphere(radius=0.5),
            "cylinder": create_cylinder_vao(self.ctx, self.prog_obj)
        }
        
        self.grid_plane = mglw.geometry.quad_2d(size=(30.0, 30.0))

        self.load_scene_json("scena.json")

        self.cam_speed = 0.05
        self.rot_speed = 1.5
        self.keys = set()

    def load_scene_json(self, filename):
        if not os.path.exists(filename):
            example_scene = {
                "camera": {
                    "position": [0.0, 2.0, 6.0],
                    "yaw": -90.0,
                    "pitch": -15.0
                },
                "shapes": [
                    {"type": "cube", "position": [-2.5, 0.5, 0.0], "rotation": [0.0, 45.0, 0.0], "color": [1.0, 0.2, 0.2], "scale": [1.0, 1.0, 1.0]},
                    {"type": "cylinder", "position": [0.0, 1.0, 0.0], "rotation": [0.0, 0.0, 0.0], "color": [0.2, 1.0, 0.2], "scale": [1.0, 2.0, 1.0]},
                    {"type": "sphere", "position": [2.5, 0.5, 0.0], "rotation": [0.0, 0.0, 0.0], "color": [0.2, 0.2, 1.0], "scale": [1.0, 1.0, 1.0]},
                    {"type": "cube", "position": [0.0, 0.5, -3.0], "rotation": [45.0, 45.0, 0.0], "color": [1.0, 1.0, 0.0], "scale": [0.5, 0.5, 0.5]}
                ]
            }
            with open(filename, 'w') as f:
                json.dump(example_scene, f, indent=4)
            print(f"Stworzono przykładowy plik: {filename}")

        with open(filename, 'r') as f:
            self.scene_data = json.load(f)

        cam_data = self.scene_data.get("camera", {})
        self.cam_pos = Vector3(cam_data.get("position", [0.0, 0.0, 5.0]))
        self.yaw = cam_data.get("yaw", -90.0)
        self.pitch = cam_data.get("pitch", 0.0)

    def on_render(self, time, frametime):
        self.ctx.clear(0.05, 0.05, 0.05)
        self.ctx.enable(moderngl.DEPTH_TEST)
        
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA

        self.update_camera()

        aspect_ratio = self.window_size[0] / self.window_size[1]
        proj = Matrix44.perspective_projection(60.0, aspect_ratio, 0.1, 100.0)
        
        front = Vector3([
            np.cos(np.radians(self.yaw)) * np.cos(np.radians(self.pitch)),
            np.sin(np.radians(self.pitch)),
            np.sin(np.radians(self.yaw)) * np.cos(np.radians(self.pitch))
        ])
        self.cam_front = front.normalized
        view = Matrix44.look_at(self.cam_pos, self.cam_pos + self.cam_front, Vector3([0.0, 1.0, 0.0]))

        self.prog_grid['m_proj'].write(proj.astype('f4'))
        self.prog_grid['m_view'].write(view.astype('f4'))
        # Obrót quada, aby leżał płasko na ziemi (oś XZ)
        grid_model = Matrix44.from_x_rotation(np.radians(-90.0))
        self.prog_grid['m_model'].write(grid_model.astype('f4'))
        self.grid_plane.render(self.prog_grid)

        self.prog_obj['m_proj'].write(proj.astype('f4'))
        self.prog_obj['m_view'].write(view.astype('f4'))

        for shape in self.scene_data.get("shapes", []):
            s_type = shape.get("type")
            if s_type not in self.geometries:
                continue
                
            rot = shape.get("rotation", [0.0, 0.0, 0.0])
            scale = shape.get("scale", [1.0, 1.0, 1.0])
            pos = shape.get("position", [0.0, 0.0, 0.0])

            model = Matrix44.from_scale(scale)
            model = model * Matrix44.from_x_rotation(np.radians(rot[0]))
            model = model * Matrix44.from_y_rotation(np.radians(rot[1]))
            model = model * Matrix44.from_z_rotation(np.radians(rot[2]))
            model = model * Matrix44.from_translation(pos)

            self.prog_obj['m_model'].write(model.astype('f4'))
            self.prog_obj['color'].value = tuple(shape.get("color", [1.0, 1.0, 1.0]))
            
            if isinstance(self.geometries[s_type], moderngl.VertexArray):
                self.geometries[s_type].render()
            else:
                self.geometries[s_type].render(self.prog_obj)

    def update_camera(self):
        # 1. Obrót kamery (Strzałki)
        if self.wnd.keys.LEFT in self.keys:
            self.yaw -= self.rot_speed
        if self.wnd.keys.RIGHT in self.keys:
            self.yaw += self.rot_speed
        if self.wnd.keys.UP in self.keys:
            self.pitch += self.rot_speed
        if self.wnd.keys.DOWN in self.keys:
            self.pitch -= self.rot_speed

        self.pitch = np.clip(self.pitch, -89.0, 89.0)

        # 2. Obliczenie aktualnych wektorów kierunkowych kamery
        front = Vector3([
            np.cos(np.radians(self.yaw)) * np.cos(np.radians(self.pitch)),
            np.sin(np.radians(self.pitch)),
            np.sin(np.radians(self.yaw)) * np.cos(np.radians(self.pitch))
        ]).normalized
        
        right = Vector3(np.cross(front, [0.0, 1.0, 0.0])).normalized

        self.cam_front = front

        # 3. Ruch kamery: Przód / Tył
        if self.wnd.keys.W in self.keys:
            self.cam_pos += front * self.cam_speed
        if self.wnd.keys.S in self.keys:
            self.cam_pos -= front * self.cam_speed
            
        # 4. Ruch kamery: W lewo / W prawo (Strafing)
        if self.wnd.keys.A in self.keys:
            self.cam_pos -= right * self.cam_speed  # Minus wektor 'right' = ruch w lewo
        if self.wnd.keys.D in self.keys:
            self.cam_pos += right * self.cam_speed  # Plus wektor 'right' = ruch w prawo

    def on_key_event(self, key, action, modifiers):
        if action == self.wnd.keys.ACTION_PRESS:
            self.keys.add(key)
        elif action == self.wnd.keys.ACTION_RELEASE:
            if key in self.keys:
                self.keys.remove(key)

if __name__ == '__main__':
    mglw.run_window_config(Zadanie3)

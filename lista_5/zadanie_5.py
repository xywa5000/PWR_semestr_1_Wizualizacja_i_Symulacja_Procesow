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
        
        # Boki
        vertices.extend([np.cos(a1)*radius,  height/2, np.sin(a1)*radius, *n1])
        vertices.extend([np.cos(a1)*radius, -height/2, np.sin(a1)*radius, *n1])
        vertices.extend([np.cos(a2)*radius, -height/2, np.sin(a2)*radius, *n2])
        
        vertices.extend([np.cos(a1)*radius,  height/2, np.sin(a1)*radius, *n1])
        vertices.extend([np.cos(a2)*radius, -height/2, np.sin(a2)*radius, *n2])
        vertices.extend([np.cos(a2)*radius,  height/2, np.sin(a2)*radius, *n2])
        
        # Góra i dół
        vertices.extend([0, height/2, 0,  0, 1, 0])
        vertices.extend([np.cos(a1)*radius, height/2, np.sin(a1)*radius, 0, 1, 0])
        vertices.extend([np.cos(a2)*radius, height/2, np.sin(a2)*radius, 0, 1, 0])
        
        vertices.extend([0, -height/2, 0,  0, -1, 0])
        vertices.extend([np.cos(a2)*radius, -height/2, np.sin(a2)*radius, 0, -1, 0])
        vertices.extend([np.cos(a1)*radius, -height/2, np.sin(a1)*radius, 0, -1, 0])

    vbo = ctx.buffer(np.array(vertices, dtype='f4'))
    return ctx.vertex_array(prog, [(vbo, '3f 3f', 'in_position', 'in_normal')])


class Zadanie5(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "Zadanie 4 - Robot mobilny sterowany z kamery TPP"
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
                        f_color = vec4(1.0, 1.0, 1.0, 0.4);
                    } else {
                        f_color = vec4(0.1, 0.1, 0.1, 0.2);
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

        self.keys = set()
        self.cam_front = Vector3([0.0, 0.0, -1.0])

        self.robot_x = 0.0
        self.robot_z = 0.0
        self.robot_theta = 0.0 
        
        # Maksymalne prędkości sterowania
        self.max_linear_speed = 3.0  # Prędkość jazdy (WASD)
        self.max_angular_speed = 2.0 # Prędkość obrotu (WASD)
        
        self.wheel_r = 0.3
        self.wheel_w = 0.1
        
        self.wheel_angle_l = 0.0
        self.wheel_angle_r = 0.0
        self.track_width = 0.9

    def load_scene_json(self, filename):
        if not os.path.exists(filename):
            example_scene = {
                "camera": {"position": [0.0, 3.0, 8.0], "yaw": -90.0, "pitch": -20.0},
                "shapes": [
                    {"type": "cube", "position": [-2.5, 0.5, 0.0], "rotation": [0.0, 45.0, 0.0], "color": [1.0, 0.2, 0.2], "scale": [1.0, 1.0, 1.0]},
                    {"type": "cylinder", "position": [0.0, 1.0, 0.0], "rotation": [0.0, 0.0, 0.0], "color": [0.2, 1.0, 0.2], "scale": [1.0, 2.0, 1.0]},
                    {"type": "sphere", "position": [2.5, 0.5, 0.0], "rotation": [0.0, 0.0, 0.0], "color": [0.2, 0.2, 1.0], "scale": [1.0, 1.0, 1.0]}
                ]
            }
            with open(filename, 'w') as f:
                json.dump(example_scene, f, indent=4)

        with open(filename, 'r') as f:
            self.scene_data = json.load(f)

        # Wartości kamery z JSON są teraz nadpisywane przez system podążania
        cam_data = self.scene_data.get("camera", {})
        self.cam_pos = Vector3(cam_data.get("position", [0.0, 0.0, 5.0]))
        self.yaw = cam_data.get("yaw", -90.0)
        self.pitch = cam_data.get("pitch", 0.0)

    def update_robot(self, dt):
        v = 0.0
        omega = 0.0

        if self.wnd.keys.W in self.keys:
            v += self.max_linear_speed
        if self.wnd.keys.S in self.keys:
            v -= self.max_linear_speed
        if self.wnd.keys.A in self.keys:
            omega -= self.max_angular_speed
        if self.wnd.keys.D in self.keys:
            omega += self.max_angular_speed

        self.robot_theta += omega * dt

        forward_x = np.cos(self.robot_theta)
        forward_z = np.sin(self.robot_theta)

        # Aktualizacja pozycji robota
        self.robot_x += forward_x * v * dt
        self.robot_z += forward_z * v * dt

        # Obliczanie prędkości obrotu kół
        v_right = v + (omega * self.track_width / 2.0)
        v_left  = v - (omega * self.track_width / 2.0)

        self.wheel_angle_r -= (v_right * dt) / self.wheel_r
        self.wheel_angle_l -= (v_left * dt) / self.wheel_r

    def update_camera(self):
        # Pozycja robota jako wektor
        robot_pos = Vector3([self.robot_x, 0.0, self.robot_z])
        
        # Wektor kierunku, w którym przodem ustawiony jest robot
        robot_forward = Vector3([np.cos(self.robot_theta), 0.0, np.sin(self.robot_theta)])
        
        follow_distance = 3.0
        follow_height = 1.8
        look_ahead = 2.0
        
        self.cam_pos = robot_pos - (robot_forward * follow_distance) + Vector3([0.0, follow_height, 0.0])
        
        cam_target = robot_pos + (robot_forward * look_ahead)
        
        self.cam_front = (cam_target - self.cam_pos).normalized

    def draw_robot(self):
        def build_matrix(scale, pre_rot_y, rot_x, local_pos):
            m_scale = Matrix44.from_scale(scale)
            m_spin = Matrix44.from_y_rotation(pre_rot_y)
            m_tilt = Matrix44.from_x_rotation(rot_x)
            m_local_t = Matrix44.from_translation(local_pos)
            m_body_r = Matrix44.from_y_rotation(self.robot_theta)
            m_body_t = Matrix44.from_translation([self.robot_x, 0.0, self.robot_z])
            
            m = m_body_t * m_body_r * m_local_t * m_tilt * m_spin * m_scale
            return m

        # CIAŁO
        body_model = build_matrix(
            scale=[1.2, 0.4, 0.8], 
            pre_rot_y=0.0, rot_x=0.0, 
            local_pos=[0.0, self.wheel_r + 0.1, 0.0]
        )
        self.prog_obj['m_model'].write(body_model.astype('f4'))
        self.prog_obj['color'].value = (1.0, 0.5, 0.0)
        self.geometries['cube'].render(self.prog_obj)

        # LEWE KOŁO (-Z)
        l_wheel_model = build_matrix(
            scale=[self.wheel_r*2, self.wheel_w, self.wheel_r*2],
            pre_rot_y=self.wheel_angle_l, rot_x=np.pi/2, 
            local_pos=[0.0, self.wheel_r, -0.45] 
        )
        self.prog_obj['m_model'].write(l_wheel_model.astype('f4'))
        self.prog_obj['color'].value = (0.2, 0.2, 0.2)
        self.geometries['cylinder'].render()
        
        # Pasek lewy
        l_spoke_model = build_matrix(
            scale=[self.wheel_r*1.9, self.wheel_w*1.05, 0.05],
            pre_rot_y=self.wheel_angle_l, rot_x=np.pi/2, 
            local_pos=[0.0, self.wheel_r, -0.45] 
        )
        self.prog_obj['m_model'].write(l_spoke_model.astype('f4'))
        self.prog_obj['color'].value = (0.9, 0.9, 0.9)
        self.geometries['cube'].render(self.prog_obj)

        # PRAWE KOŁO (+Z)
        r_wheel_model = build_matrix(
            scale=[self.wheel_r*2, self.wheel_w, self.wheel_r*2],
            pre_rot_y=self.wheel_angle_r, rot_x=np.pi/2, 
            local_pos=[0.0, self.wheel_r, 0.45]
        )
        self.prog_obj['m_model'].write(r_wheel_model.astype('f4'))
        self.prog_obj['color'].value = (0.2, 0.2, 0.2)
        self.geometries['cylinder'].render()

        # Pasek prawy
        r_spoke_model = build_matrix(
            scale=[self.wheel_r*1.9, self.wheel_w*1.05, 0.05],
            pre_rot_y=self.wheel_angle_r, rot_x=np.pi/2, 
            local_pos=[0.0, self.wheel_r, 0.45]
        )
        self.prog_obj['m_model'].write(r_spoke_model.astype('f4'))
        self.prog_obj['color'].value = (0.9, 0.9, 0.9)
        self.geometries['cube'].render(self.prog_obj)


    def on_render(self, time, frametime):
        self.ctx.clear(0.05, 0.05, 0.05)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA

        # Najpierw aktualizacja fizyki robota, potem dopasowanie kamery do nowej pozycji
        self.update_robot(frametime)
        self.update_camera()

        aspect_ratio = self.window_size[0] / self.window_size[1]
        proj = Matrix44.perspective_projection(60.0, aspect_ratio, 0.1, 100.0)
        view = Matrix44.look_at(self.cam_pos, self.cam_pos + self.cam_front, Vector3([0.0, 1.0, 0.0]))

        self.prog_grid['m_proj'].write(proj.astype('f4'))
        self.prog_grid['m_view'].write(view.astype('f4'))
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

            m_scale = Matrix44.from_scale(scale)
            m_rx = Matrix44.from_x_rotation(np.radians(rot[0]))
            m_ry = Matrix44.from_y_rotation(np.radians(rot[1]))
            m_rz = Matrix44.from_z_rotation(np.radians(rot[2]))
            m_trans = Matrix44.from_translation(pos)
            
            model = m_trans * m_rz * m_ry * m_rx * m_scale

            self.prog_obj['m_model'].write(model.astype('f4'))
            self.prog_obj['color'].value = tuple(shape.get("color", [1.0, 1.0, 1.0]))
            
            if isinstance(self.geometries[s_type], moderngl.VertexArray):
                self.geometries[s_type].render()
            else:
                self.geometries[s_type].render(self.prog_obj)

        self.draw_robot()

    def on_key_event(self, key, action, modifiers):
        if action == self.wnd.keys.ACTION_PRESS:
            self.keys.add(key)
        elif action == self.wnd.keys.ACTION_RELEASE:
            if key in self.keys:
                self.keys.remove(key)

if __name__ == '__main__':
    mglw.run_window_config(Zadanie5)

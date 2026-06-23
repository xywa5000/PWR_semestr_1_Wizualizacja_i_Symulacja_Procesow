import moderngl_window as mglw
import moderngl
import numpy as np
from pyrr import Matrix44, Vector3

class Zadanie2(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "Zadanie 2."
    window_size = (800, 600)
    resizable = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.prog_spheres = self.ctx.program(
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
                    v_normal = in_normal; 
                }
            ''',
            fragment_shader='''
                #version 330
                in vec3 v_normal;
                uniform vec3 color;
                out vec4 f_color;

                void main() {
                    vec3 light_dir = normalize(vec3(1.0, 1.0, 1.0));
                    float lum = max(dot(normalize(v_normal), light_dir), 0.15);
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
                        f_color = vec4(0.2, 0.2, 0.2, 0.2);
                    }
                }
            '''
        )

        # Geometria
        self.sphere = mglw.geometry.sphere(radius=0.6)
        self.grid_plane = mglw.geometry.quad_2d(size=(30.0, 30.0))

        self.spheres_data = [
            (Vector3([-2.0, 0.0, 0.0]), (1.0, 0.0, 0.0)),
            (Vector3([ 0.0, 0.0, 0.0]), (0.0, 1.0, 0.0)),
            (Vector3([ 2.0, 0.0, 0.0]), (0.0, 0.0, 1.0)),
        ]

        self.cam_pos = Vector3([0.0, 2.0, 5.0])
        self.yaw = -90.0
        self.pitch = -15.0
        self.cam_speed = 0.05
        self.rot_speed = 1.5

        self.projection_type = 'perspective'  # Domyślnie perspektywa
        self.fov = 60.0                       # Kąt widzenia (Field of View) dla perspektywy
        self.ortho_size = 4.0                 # Rozmiar dla ortograficznej
        self.near = 0.1
        self.far = 100.0

        self.keys = set()
        print("--- Instrukcja ---")
        print("W/S - Przód/Tył | Strzałki - Obrót kamery")
        print("P - Projekcja Perspektywiczna | O - Projekcja Ortograficzna")
        print("Z/X - Zmniejsz/Zwiększ FOV (Tylko w perspektywie)")
        print("------------------")

    def on_render(self, time, frametime):
        self.ctx.clear(0.1, 0.1, 0.1)
        self.ctx.enable(moderngl.DEPTH_TEST)

        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA

        self.update_camera()

        aspect_ratio = self.window_size[0] / self.window_size[1]

        if self.projection_type == 'perspective':
            proj = Matrix44.perspective_projection(self.fov, aspect_ratio, self.near, self.far)
        else:
            proj = Matrix44.orthogonal_projection(
                -self.ortho_size * aspect_ratio, self.ortho_size * aspect_ratio, 
                -self.ortho_size, self.ortho_size, 
                -10.0, self.far
            )

        front = Vector3([
            np.cos(np.radians(self.yaw)) * np.cos(np.radians(self.pitch)),
            np.sin(np.radians(self.pitch)),
            np.sin(np.radians(self.yaw)) * np.cos(np.radians(self.pitch))
        ])
        self.cam_front = front.normalized
        
        view = Matrix44.look_at(self.cam_pos, self.cam_pos + self.cam_front, Vector3([0.0, 1.0, 0.0]))

        self.prog_grid['m_proj'].write(proj.astype('f4'))
        self.prog_grid['m_view'].write(view.astype('f4'))
        
        model_grid = Matrix44.from_translation([0.0, -0.6, 0.0]) * Matrix44.from_x_rotation(np.radians(-90.0))
        self.prog_grid['m_model'].write(model_grid.astype('f4'))
        self.grid_plane.render(self.prog_grid)

        self.prog_spheres['m_proj'].write(proj.astype('f4'))
        self.prog_spheres['m_view'].write(view.astype('f4'))

        for pos, col in self.spheres_data:
            model = Matrix44.from_translation(pos)
            self.prog_spheres['m_model'].write(model.astype('f4'))
            self.prog_spheres['color'].value = col
            self.sphere.render(self.prog_spheres)

    def update_camera(self):
        if self.wnd.keys.W in self.keys:
            self.cam_pos += self.cam_front * self.cam_speed
        if self.wnd.keys.S in self.keys:
            self.cam_pos -= self.cam_front * self.cam_speed
        if self.wnd.keys.LEFT in self.keys:
            self.yaw -= self.rot_speed
        if self.wnd.keys.RIGHT in self.keys:
            self.yaw += self.rot_speed
        if self.wnd.keys.UP in self.keys:
            self.pitch += self.rot_speed
        if self.wnd.keys.DOWN in self.keys:
            self.pitch -= self.rot_speed

        self.pitch = np.clip(self.pitch, -89.0, 89.0)

    def on_key_event(self, key, action, modifiers):
        if action == self.wnd.keys.ACTION_PRESS:
            self.keys.add(key)
        elif action == self.wnd.keys.ACTION_RELEASE:
            if key in self.keys:
                self.keys.remove(key)

        if action == self.wnd.keys.ACTION_PRESS:
            if key == self.wnd.keys.P:
                self.projection_type = 'perspective'
                print(f"Zmieniono projekcję na: {self.projection_type} (FOV: {self.fov})")
            elif key == self.wnd.keys.O:
                self.projection_type = 'ortho'
                print(f"Zmieniono projekcję na: {self.projection_type}")
            
            elif key == self.wnd.keys.Z:
                self.fov = max(10.0, self.fov - 5.0)  
                print(f"Zmniejszono FOV: {self.fov}")
            elif key == self.wnd.keys.X:
                self.fov = min(150.0, self.fov + 5.0) 
                print(f"Zwiększono FOV: {self.fov}")

if __name__ == '__main__':
    mglw.run_window_config(Zadanie2)

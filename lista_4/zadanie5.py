from OpenGL.GL import *
from OpenGL.GLUT import *
import numpy as np
import math as mt
import ctypes
import sys

vsc = """
attribute vec3 pozycja;
attribute vec4 kolor;
varying vec4 frag_kolor;
uniform mat4 transform; 

void main() {
    gl_Position = transform * vec4(pozycja, 1.0);
    frag_kolor = kolor;
} """

fsc = """
varying vec4 frag_kolor;
void main() {
    gl_FragColor = frag_kolor;
} """

prog = None
vao = None
index_count = 0

theta = 0.0          
is_rotating = False  

def doShaders():
    global prog
    
    vshader = glCreateShader(GL_VERTEX_SHADER)
    glShaderSource(vshader, vsc)
    glCompileShader(vshader)
    if not glGetShaderiv(vshader, GL_COMPILE_STATUS):
        print("Błąd kompilacji Vertex Shadera:", glGetShaderInfoLog(vshader).decode())

    fshader = glCreateShader(GL_FRAGMENT_SHADER)
    glShaderSource(fshader, fsc)
    glCompileShader(fshader)
    if not glGetShaderiv(fshader, GL_COMPILE_STATUS):
        print("Błąd kompilacji Fragment Shadera:", glGetShaderInfoLog(fshader).decode())

    prog = glCreateProgram()
    glAttachShader(prog, vshader)
    glAttachShader(prog, fshader)
    glLinkProgram(prog)
    if not glGetProgramiv(prog, GL_LINK_STATUS):
        print("Błąd linkowania programu:", glGetProgramInfoLog(prog))
        
    glUseProgram(prog)

def createSphere(r, q):
    if q < 3: q = 3 
    
    positions = []
    colors = []
    indices = []

    for i in range(q + 1):
        phi = -mt.pi / 2.0 + mt.pi * i / q  
        for j in range(q + 1):
            theta_ang = 2.0 * mt.pi * j / q  
            
            x = r * mt.cos(phi) * mt.cos(theta_ang)
            y = r * mt.sin(phi)
            z = r * mt.cos(phi) * mt.sin(theta_ang)
            positions.append([x, y, z])
            
            rc = (x / r + 1.0) / 2.0
            gc = (y / r + 1.0) / 2.0
            bc = (z / r + 1.0) / 2.0
            colors.append((rc, gc, bc, 1.0))

    for i in range(q):
        for j in range(q):
            p1 = i * (q + 1) + j
            p2 = p1 + 1
            p3 = (i + 1) * (q + 1) + j
            p4 = p3 + 1
            
            indices.extend([p1, p2, p3])
            indices.extend([2, p4, p3]) 

    indices = []
    for i in range(q):
        for j in range(q):
            p1 = i * (q + 1) + j
            p2 = p1 + 1
            p3 = (i + 1) * (q + 1) + j
            p4 = p3 + 1
            indices.extend([p1, p2, p3])
            indices.extend([p2, p4, p3])

    return setupVAO(positions, indices, colors)

def setupVAO(positions, indices, colors):
    global prog

    data = np.zeros(len(positions), [("poz", np.float32, 3), ("kol", np.float32, 4)])
    data["poz"] = positions
    data["kol"] = colors

    current_vao = glGenVertexArrays(1)
    glBindVertexArray(current_vao)

    vbo = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, vbo)
    glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

    stride = data.strides[0]
    pos_loc = glGetAttribLocation(prog, "pozycja")
    glEnableVertexAttribArray(pos_loc)
    glVertexAttribPointer(pos_loc, 3, GL_FLOAT, False, stride, ctypes.c_void_p(0))

    col_loc = glGetAttribLocation(prog, "kolor")
    glEnableVertexAttribArray(col_loc)
    offset_kol = ctypes.c_void_p(data.dtype["poz"].itemsize)
    glVertexAttribPointer(col_loc, 4, GL_FLOAT, False, stride, offset_kol)

    inds = np.array(indices, dtype=np.uint32)
    ebo = glGenBuffers(1)
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, inds.nbytes, inds, GL_STATIC_DRAW)

    glBindVertexArray(0)
    return current_vao, len(indices)

def keyboard(k, x, y):
    global is_rotating
    key = k.decode("utf-8")
    if key == ' ': 
        is_rotating = not is_rotating
        print(f"Obrót automatyczny: {'URUCHOMIONY' if is_rotating else 'WSTRZYMANY'}")
    elif key == 'q' or key == 'Q':
        glutLeaveMainLoop()
        sys.exit(0)

def show():
    global theta, is_rotating, vao, index_count
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glUseProgram(prog)

    if is_rotating:
        theta += 0.015  

    fovy = mt.radians(45.0)
    aspect = 1.0
    near = 0.1
    far = 100.0
    f = 1.0 / mt.tan(fovy / 2.0)
    
    proj_matrix = np.array([
        [f/aspect, 0, 0, 0],
        [0, f, 0, 0],
        [0, 0, (far+near)/(near-far), (2.0*far+near)/(near-far)], 
        [0, 0, -1, 0]
    ], dtype=np.float32)
    
    proj_matrix = np.zeros((4, 4), dtype=np.float32)
    proj_matrix[0, 0] = 1.0 / (mt.tan(mt.radians(45) / 2.0))
    proj_matrix[1, 1] = proj_matrix[0, 0]
    proj_matrix[2, 2] = -(far + near) / (far - near)
    proj_matrix[2, 3] = -(2.0 * far * near) / (far - near)
    proj_matrix[3, 2] = -1.0

    trans_matrix = np.eye(4, dtype=np.float32)
    trans_matrix[2, 3] = -4.0 

    c = mt.cos(theta)
    s = mt.sin(theta)
    rot_x = np.array([[1,0,0,0], [0,c,-s,0], [0,s,c,0], [0,0,0,1]], dtype=np.float32)
    rot_y = np.array([[c,0,s,0], [0,1,0,0], [-s,0,c,0], [0,0,0,1]], dtype=np.float32)
    rotation_matrix = np.matmul(rot_x, rot_y)

    model_view = np.matmul(trans_matrix, rotation_matrix)
    mvp_matrix = np.matmul(proj_matrix, model_view)

    transform_loc = glGetUniformLocation(prog, "transform")
    glUniformMatrix4fv(transform_loc, 1, GL_TRUE, mvp_matrix)

    glBindVertexArray(vao)
    glDrawElements(GL_TRIANGLES, index_count, GL_UNSIGNED_INT, None)

    glutSwapBuffers()
    glutPostRedisplay()

print("KULA")
r_param = float(input("Podaj promień kuli r (np. 1.0): "))
q_param = int(input("Podaj dokładność q (np. 30): "))

glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DEPTH | GLUT_DOUBLE)
glutInitWindowSize(800, 800)
glutCreateWindow(b"Zadanie 5 - Wielokolorowa Kula")

glClearColor(0.2, 0.2, 0.2, 1.0)
glEnable(GL_DEPTH_TEST)

doShaders()
vao, index_count = createSphere(r_param, q_param)

glutDisplayFunc(show)
glutIdleFunc(show)
glutKeyboardFunc(keyboard)
glutMainLoop()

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

def doShaders():
    global prog
    prog = glCreateProgram()

    vshader = glCreateShader(GL_VERTEX_SHADER)
    glShaderSource(vshader, vsc)
    glCompileShader(vshader)

    fshader = glCreateShader(GL_FRAGMENT_SHADER)
    glShaderSource(fshader, fsc)
    glCompileShader(fshader)

    glAttachShader(prog, vshader)
    glAttachShader(prog, fshader)
    glLinkProgram(prog)
    glUseProgram(prog)

def setupVAO(positions, indices, color=(0.2, 0.6, 0.9, 1.0)):
    global prog

    data = np.zeros(len(positions), [("poz", np.float32, 3), ("kol", np.float32, 4)])
    data["poz"] = positions
    data["kol"] = [color] * len(positions)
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


def createPrism(a, b, c):
    """Prostopadłościan"""
    x, y, z = a/2, b/2, c/2
    v = [
        [-x,-y,-z], [x,-y,-z], [x,y,-z], [-x,y,-z], 
        [-x,-y, z], [x,-y, z], [x,y, z], [-x,y, z]  
    ]
    idx = [
        0,1,2, 0,2,3, 4,5,6, 4,6,7, 0,4,7, 0,7,3,
        1,5,6, 1,6,2, 3,2,6, 3,6,7, 0,1,5, 0,5,4
    ]
    return setupVAO(v, idx, (0.8, 0.2, 0.2, 1.0))

def createPyramid(d, h):
    """Ostrosłup o podstawie trójkąta równobocznego"""
    R = d / mt.sqrt(3)
    v = [
        [0, h/2, 0], 
        [R * mt.cos(mt.pi/2), -h/2, R * mt.sin(mt.pi/2)],
        [R * mt.cos(7*mt.pi/6), -h/2, R * mt.sin(7*mt.pi/6)],
        [R * mt.cos(11*mt.pi/6), -h/2, R * mt.sin(11*mt.pi/6)]
    ]
    idx = [0,1,2, 0,2,3, 0,3,1, 1,2,3]
    return setupVAO(v, idx, (0.2, 0.8, 0.2, 1.0))

def createCylinder(r, h, N=32):
    """Cylinder o wysokości h i promieniu r"""
    v, idx = [], []
    for i in range(N):
        ang = 2.0 * mt.pi * i / N
        x, z = r * mt.cos(ang), r * mt.sin(ang)
        v.append([x, -h/2, z]); v.append([x, h/2, z])
        v1, v2 = 2*i, 2*i+1
        v3, v4 = 2*((i+1)%N), 2*((i+1)%N)+1
        idx.extend([v1, v2, v3, v2, v4, v3])
    idx_srodek_dol = 2 * N
    idx_srodek_gora = 2 * N + 1
    v.append([0.0, -h/2, 0.0]) 
    v.append([0.0, h/2, 0.0]) 
    for i in range(N):
        v1 = 2 * i
        v2 = 2 * i + 1
        v3 = 2 * ((i + 1) % N)
        v4 = 2 * ((i + 1) % N) + 1
        idx.extend([idx_srodek_dol, v3, v1])
        idx.extend([idx_srodek_gora, v1, v4])
    return setupVAO(v, idx, (0.2, 0.2, 0.8, 1.0))

def createCone(r, h, N=32):
    """Stożek o wysokości h i promieniu r"""
    v = [[0, h/2, 0]] 
    idx = []
    for i in range(N):
        ang = 2.0 * mt.pi * i / N
        v.append([r * mt.cos(ang), -h/2, r * mt.sin(ang)])
        idx.extend([0, i+1, (i+1)%N + 1])
    return setupVAO(v, idx, (0.8, 0.8, 0.2, 1.0))

def chooseShape(wybor):
    """Zmienia aktualnie renderowaną bryłę na podstawie wyboru [cite: 380]"""
    global vao, index_count
    
    if wybor == '1':
        print("\nKonfiguracja Prostopadłościanu")
        a, b, c = map(float, input("Podaj wymiary (a b c): ").split())
        vao, index_count = createPrism(a, b, c)
    elif wybor == '2':
        print("\nKonfiguracja Ostrosłupa")
        d, h = map(float, input("Podaj parametry (d h): ").split())
        vao, index_count = createPyramid(d, h)
    elif wybor == '3':
        print("\nKonfiguracja Cylindra")
        r, h = map(float, input("Podaj parametry (r h): ").split())
        vao, index_count = createCylinder(r, h)
    elif wybor == '4':
        print("\nKonfiguracja Stożka")
        r, h = map(float, input("Podaj parametry (r h): ").split())
        vao, index_count = createCone(r, h)
        
    print("\nSterowanie w oknie graficznym:")
    print("Klawisze [1-4] - Zmiana bryły | Klawisz [q] - Wyjście")

def keyboard(k, x, y):
    """Callback obsługujący zdarzenia klawiatury bezpośrednio z okna GLUT """
    key = k.decode("utf-8")
    
    if key in ['1', '2', '3', '4']:
        chooseShape(key)
        glutPostRedisplay()  
    elif key == 'q' or key == 'Q':
        print("\nZamykanie programu...")
        glutLeaveMainLoop()   
        sys.exit(0)

def show():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glUseProgram(prog)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glRotate(45, 1, 1, 0)
    glScale(0.5, 0.5, 0.5)

    mvp_matrix = glGetFloatv(GL_MODELVIEW_MATRIX)

    transform_loc = glGetUniformLocation(prog, "transform")
    glUniformMatrix4fv(transform_loc, 1, GL_FALSE, mvp_matrix)

    glBindVertexArray(vao)
    glDrawElements(GL_TRIANGLES, index_count, GL_UNSIGNED_INT, None)

    glutSwapBuffers()
    
glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DEPTH | GLUT_DOUBLE)
glutInitWindowSize(800, 800)
glutCreateWindow(b"Zadanie 2 - Bryly 3D")
glEnable(GL_DEPTH_TEST)

doShaders()
print("Wybierz bryłę startową:")
print("1-Prostopadłościan, 2-Ostrosłup, 3-Cylinder, 4-Stożek")
start_wybor = input("Wybór: ")
chooseShape(start_wybor)

glutDisplayFunc(show)
glutIdleFunc(show)
glutKeyboardFunc(keyboard)  
glutMainLoop()
